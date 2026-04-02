import asyncio
import websockets
import json
import redis
import asyncpg
import logging
from datetime import datetime
import os

logging.basicConfig(level=logging.INFO)

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@127.0.0.1:5432/vessel_db")
API_KEY = os.getenv("AISSTREAM_API_KEY", "YOUR_FREE_API_KEY")

redis_client = redis.Redis.from_url(REDIS_URL, decode_responses=True)

AISSTREAM_URL = "wss://stream.aisstream.io/v0/stream"

async def check_terminal_intersection(conn, lon, lat):
    try:
        query = """
            SELECT terminal_id, name, facility_type, owner 
            FROM terminals 
            WHERE ST_Contains(polygon, ST_SetSRID(ST_MakePoint($1, $2), 4326))
            LIMIT 1;
        """
        row = await conn.fetchrow(query, lon, lat)
        return row
    except Exception as e:
        logging.error(f"Geofence query error: {e}")
        return None

async def handle_draught_change(conn, mmsi, new_draught, old_draught, terminal_info, timestamp):
    if old_draught == 0: return

    pct_change = abs(new_draught - old_draught) / old_draught
    
    if pct_change > 0.10: 
        event_type = "LOAD (DRAUGHT_INCREASE)" if new_draught > old_draught else "UNLOAD (DRAUGHT_DECREASE)"
        
        logging.info(f"🚨 HEURISTIC TRIGGERED: {event_type} for MMSI {mmsi} at {terminal_info['name']}.")
        
        try:
            await conn.execute("""
                INSERT INTO terminal_events 
                (mmsi, terminal_id, event_type, draught_before, draught_after, event_time)
                VALUES ($1, $2, $3, $4, $5, $6)
            """, mmsi, terminal_info['terminal_id'], event_type, old_draught, new_draught, timestamp)

            redis_client.publish('trade_events', json.dumps({
                "mmsi": mmsi,
                "terminal_owner": terminal_info['owner'],
                "event_type": event_type,
                "timestamp": timestamp.isoformat()
            }))
        except Exception as e:
            logging.error(f"Insert event error: {e}")

async def process_message(conn, msg):
    try:
        data = json.loads(msg)
        
        if data["MessageType"] == "PositionReport":
            mmsi = data["MetaData"]["MMSI"]
            msg = data["Message"]["PositionReport"]
            lat = msg["Latitude"]
            lon = msg["Longitude"]
            heading = msg.get("TrueHeading", 511)
            sog = msg.get("Sog", 0)
            cog = msg.get("Cog", 0)
            
            redis_client.set(f"vessel:{mmsi}:pos", json.dumps({"lat": lat, "lon": lon, "heading": heading, "sog": sog, "cog": cog}))
            # Index active vessel
            redis_client.sadd("vessels:active", mmsi)
            
        elif data["MessageType"] == "ShipStaticData":
            mmsi = data["MetaData"]["MMSI"]
            msg = data["Message"]["ShipStaticData"]
            new_draught = msg["MaximumStaticDraught"]
            ship_type = msg.get("Type", 0)
            name = msg.get("Name", "Unknown").strip()
            destination = msg.get("Destination", "Unknown").strip()
            
            redis_client.set(f"vessel:{mmsi}:type", ship_type)
            redis_client.set(f"vessel:{mmsi}:name", name)
            redis_client.set(f"vessel:{mmsi}:dest", destination)
            
            # Index specialized types for prioritized API fetching
            if 80 <= ship_type <= 89:
                redis_client.sadd("vessels:tankers", mmsi)
            elif 70 <= ship_type <= 79:
                redis_client.sadd("vessels:cargo", mmsi)
            
            cached_draught = redis_client.get(f"vessel:{mmsi}:draught")
            old_draught = float(cached_draught) if cached_draught else new_draught

            pos = redis_client.get(f"vessel:{mmsi}:pos")
            if pos and new_draught != old_draught:
                pos_data = json.loads(pos)
                terminal_info = await check_terminal_intersection(conn, pos_data['lon'], pos_data['lat'])
                
                if terminal_info:
                    await handle_draught_change(conn, mmsi, new_draught, old_draught, terminal_info, datetime.now())

            redis_client.set(f"vessel:{mmsi}:draught", new_draught)
            
    except Exception as e:
        pass # Ignore minor parse errors from bad AIS data

async def subscribe_ais():
    conn = None
    while not conn:
        try:
            conn = await asyncpg.connect(DATABASE_URL)
            logging.info("Connected to PostGIS.")
        except Exception as e:
            logging.error(f"Waiting for database to resolve and accept connections: {e}")
            await asyncio.sleep(5)
            
    if API_KEY == "test_key" or API_KEY == "YOUR_FREE_API_KEY":
        logging.warning("⚠️ USING PLACEHOLDER API KEY! Please get a real key from AISStream.io and put it in .env")

    subscribe_message = {
        "APIKey": API_KEY,
        "BoundingBoxes": [[[-90, -180], [90, 180]]],
        "FilterMessageTypes": ["PositionReport", "ShipStaticData"]
    }

    while True:
        try:
            async with websockets.connect(AISSTREAM_URL) as websocket:
                await websocket.send(json.dumps(subscribe_message))
                logging.info("Connected to AISStream and subscribed.")
                
                while True:
                    message = await websocket.recv()
                    asyncio.create_task(process_message(conn, message))
                    
        except websockets.exceptions.ConnectionClosed as e:
            logging.error(f"WebSocket closed by server (invalid API Key?). Retrying in 5s... {e}")
            await asyncio.sleep(5)
        except Exception as e:
            logging.error(f"WebSocket Connection Error: {e}")
            await asyncio.sleep(5)

if __name__ == "__main__":
    asyncio.run(subscribe_ais())
