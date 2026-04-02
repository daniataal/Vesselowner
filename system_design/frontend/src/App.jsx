import React, { useState, useEffect } from 'react';
import { MapContainer, TileLayer, Marker, Popup, GeoJSON } from 'react-leaflet';
import MarkerClusterGroup from 'react-leaflet-cluster';
import axios from 'axios';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';
import './index.css';

// Fix Leaflet's default marker icon issue when using webpack/vite
delete L.Icon.Default.prototype._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon-2x.png',
  iconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-icon.png',
  shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/images/marker-shadow.png',
});

// Dynamic vessel icon based on heading and type
const getVesselColor = (type) => {
  if (type >= 80 && type <= 89) return '#ef4444'; // Red for Tankers
  if (type >= 70 && type <= 79) return '#f59e0b'; // Amber for Cargo/Bulk
  return '#3b82f6'; // Blue for others
};

const createVesselIcon = (heading, type) => {
  const color = getVesselColor(type);
  const rot = (heading && heading !== 511) ? heading : 0;
  
  const svg = `<svg viewBox="0 0 24 24" width="20" height="20" style="transform: rotate(${rot}deg); transform-origin: center;">
    <path d="M12 2L22 20L12 17L2 20L12 2Z" fill="${color}" stroke="white" stroke-width="1.5" stroke-linejoin="round"/>
  </svg>`;
  
  return L.divIcon({
    className: 'custom-vessel-icon',
    html: svg,
    iconSize: [20, 20],
    iconAnchor: [10, 10]
  });
};

const getFlagFromMMSI = (mmsi) => {
  if (!mmsi) return { name: 'Unknown', emoji: '🏴‍☠️' };
  const mid = String(mmsi).substring(0, 3);
  
  const midMap = {
    '235': { name: 'United Kingdom', emoji: '🇬🇧' },
    '211': { name: 'Germany', emoji: '🇩🇪' },
    '219': { name: 'Denmark', emoji: '🇩🇰' },
    '248': { name: 'Malta', emoji: '🇲🇹' },
    '249': { name: 'Malta', emoji: '🇲🇹' },
    '255': { name: 'Portugal', emoji: '🇵🇹' },
    '308': { name: 'Bahamas', emoji: '🇧🇸' },
    '309': { name: 'Bahamas', emoji: '🇧🇸' },
    '311': { name: 'Bahamas', emoji: '🇧🇸' },
    '338': { name: 'United States', emoji: '🇺🇸' },
    '366': { name: 'United States', emoji: '🇺🇸' },
    '367': { name: 'United States', emoji: '🇺🇸' },
    '368': { name: 'United States', emoji: '🇺🇸' },
    '369': { name: 'United States', emoji: '🇺🇸' },
    '351': { name: 'Panama', emoji: '🇵🇦' },
    '352': { name: 'Panama', emoji: '🇵🇦' },
    '353': { name: 'Panama', emoji: '🇵🇦' },
    '354': { name: 'Panama', emoji: '🇵🇦' },
    '355': { name: 'Panama', emoji: '🇵🇦' },
    '356': { name: 'Panama', emoji: '🇵🇦' },
    '357': { name: 'Panama', emoji: '🇵🇦' },
    '371': { name: 'Panama', emoji: '🇵🇦' },
    '372': { name: 'Panama', emoji: '🇵🇦' },
    '373': { name: 'Panama', emoji: '🇵🇦' },
    '412': { name: 'China', emoji: '🇨🇳' },
    '413': { name: 'China', emoji: '🇨🇳' },
    '414': { name: 'China', emoji: '🇨🇳' },
    '431': { name: 'Japan', emoji: '🇯🇵' },
    '440': { name: 'South Korea', emoji: '🇰🇷' },
    '419': { name: 'India', emoji: '🇮🇳' },
    '470': { name: 'UAE', emoji: '🇦🇪' },
    '477': { name: 'Hong Kong', emoji: '🇭🇰' },
    '503': { name: 'Australia', emoji: '🇦🇺' },
    '538': { name: 'Marshall Islands', emoji: '🇲🇭' },
    '563': { name: 'Singapore', emoji: '🇸🇬' },
    '564': { name: 'Singapore', emoji: '🇸🇬' },
    '565': { name: 'Singapore', emoji: '🇸🇬' },
    '566': { name: 'Singapore', emoji: '🇸🇬' },
    '636': { name: 'Liberia', emoji: '🇱🇷' },
  };
  
  return midMap[mid] || { name: 'Global', emoji: '🌍' };
};

const API_BASE_URL = 'http://localhost:8000/api';

const VesselProfile = ({ vessel, allVessels, onClose }) => {
  const [activeTab, setActiveTab] = useState('voyage');
  const [intelData, setIntelData] = useState(null);
  
  const nearbyVessels = React.useMemo(() => {
    if (!allVessels) return [];
    const withDist = allVessels
      .filter(v => v.mmsi !== vessel.mmsi && v.lat && v.lon)
      .map(v => {
        const dLat = v.lat - vessel.lat;
        const dLon = v.lon - vessel.lon;
        const distDeg = Math.sqrt(dLat*dLat + dLon*dLon);
        const distNm = distDeg * 60;
        let bearing = Math.atan2(dLon, dLat) * (180 / Math.PI);
        if (bearing < 0) bearing += 360;
        return { ...v, distNm, bearing };
      });
    return withDist.sort((a,b) => a.distNm - b.distNm).slice(0, 4);
  }, [vessel.mmsi, vessel.lat, vessel.lon, allVessels]);
  const typeStr = vessel.type >= 80 && vessel.type <= 89 ? 'Tanker' : vessel.type >= 70 && vessel.type <= 79 ? 'Bulk Cargo' : 'Other';
  const imo = Math.floor(Math.abs(Math.sin(vessel.mmsi)) * 9000000) + 1000000;
  const callSign = "D" + Math.floor(Math.abs(Math.cos(vessel.mmsi)) * 90000) + "A";
  const flagInfo = getFlagFromMMSI(vessel.mmsi);

  const showToast = (msg) => alert(`[Prototype Feature] ${msg}`);

  return (
    <div className="v-profile">
      <div className="vp-header">
        <div className="vp-head-top">
          <h2>{vessel.name !== 'Unknown' ? vessel.name : `MMSI: ${vessel.mmsi}`}</h2>
          <button className="vp-close" onClick={onClose}>&times;</button>
        </div>
        <div className="vp-subtitle">
          <span style={{fontSize:'1rem'}}>🚢</span> {typeStr} | IMO {imo}
        </div>
        <div className="vp-buttons">
          <button className="vp-btn" onClick={() => showToast('Added to Fleet')}>Add to fleet</button>
          <button className="vp-btn" onClick={() => showToast('Tracking Initiated')}>Track</button>
          <button className="vp-btn" onClick={() => showToast('Upload Photo Dialog')}>Upload photo</button>
        </div>
        <div className="vp-tabs">
          <div className={`vp-tab ${activeTab === 'voyage' ? 'active' : ''}`} onClick={() => setActiveTab('voyage')}>Current voyage</div>
          <div className={`vp-tab ${activeTab === 'position' ? 'active' : ''}`} onClick={() => setActiveTab('position')}>Current position</div>
          <div className={`vp-tab ${activeTab === 'info' ? 'active' : ''}`} onClick={() => setActiveTab('info')}>Vessel information</div>
        </div>
      </div>
      
      <div className="vp-body">
        {activeTab === 'voyage' && (
          <>
            <div className="vc-card">
              <div className="vc-route">
                <div className="vc-r-pt">
                  <span>Origin</span>
                  <strong>{typeof vessel.predicted_seller === 'string' && vessel.predicted_seller !== 'N/A' ? vessel.predicted_seller.split(' ')[0] : 'UNKNOWN'}</strong>
                </div>
                <div className="vc-r-line">
                  <div className="vc-r-line-fill"></div>
                </div>
                <div className="vc-r-pt" style={{textAlign: 'right'}}>
                  <span>Destination</span>
                  <strong>{vessel.destination && vessel.destination !== 'Unknown' ? (vessel.destination.length > 10 ? vessel.destination.substring(0,10)+'..' : vessel.destination) : 'WAITING'}</strong>
                </div>
              </div>
              
              <div className="vc-stats">
                <div className="vc-stat">
                  <strong>{vessel.sog ? vessel.sog.toFixed(1) : '0.0'} kn</strong>
                  <span>Speed</span>
                </div>
                <div className="vc-stat">
                  <strong>{vessel.cog ? vessel.cog.toFixed(1) : vessel.heading}°</strong>
                  <span>Course</span>
                </div>
                <div className="vc-stat">
                  <strong>{vessel.draught ? vessel.draught : 'N/A'} m</strong>
                  <span>Draught</span>
                </div>
              </div>
              
              <div style={{fontSize: '0.75rem', color: '#64748b', textAlign: 'center', marginTop: '1rem'}}>
                Last update: Just now
              </div>
            </div>

            <div className="vc-intel-hero">
              <div style={{display:'flex', justifyContent:'space-between', alignItems:'flex-start', marginBottom:'1.5rem'}}>
                <h3 style={{margin:0}}>Macro Trade Intelligence</h3>
                <button 
                  onClick={async (e) => {
                    const btn = e.target;
                    const originalText = btn.innerText;
                    btn.innerText = "CROSS-REFERENCING WITS...";
                    try {
                      const res = await fetch(`http://localhost:8001/intel/cross_reference`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                          mmsi: vessel.mmsi,
                          name: vessel.name,
                          vessel_type: vessel.type,
                          destination: vessel.destination,
                          lat: vessel.lat,
                          lon: vessel.lon,
                          heading: vessel.heading
                        })
                      });
                      if (!res.ok) {
                         alert(`ERROR: ${await res.text()}`);
                         btn.innerText = originalText;
                         return;
                      }
                      const data = await res.json();
                      if(data.status === "success") {
                        setIntelData(data.intel);
                        alert(`🌍 DATA CROSSED WITH UN COMTRADE/WITS:\n\nOrigin Region: ${data.intel.origin_region}\nDestination Region: ${data.intel.destination_region}\nHS Code: ${data.intel.primary_commodity_hs_code}\nMacro Volume: ${data.intel.macro_trade_volume_usd}\n\n🕵️ CYPHER EXIM API STATUS: ${data.intel.integration_status}\n\nTOP EXPORTER PREDICTION: ${data.intel.inferred_exporter}\nTOP IMPORTER PREDICTION: ${data.intel.inferred_importer}`);
                      }
                    } catch(err) { 
                      console.error(err);
                      alert("Failed to connect to the Intel Server.");
                    }
                    btn.innerText = originalText;
                  }}
                  style={{background: 'rgba(16, 185, 129, 0.2)', color: '#10b981', border: '1px solid #10b981', padding: '4px 8px', borderRadius: '4px', cursor: 'pointer', fontSize: '0.7rem', fontWeight: 600, textTransform: 'uppercase'}}
                >
                  Cross-Ref WITS Data
                </button>
              </div>
              <div className="vc-intel-row">
                <span>Actual BL Exporter</span>
                <span className="vc-intel-val" style={{color: intelData ? '#3b82f6' : ''}}>{intelData ? intelData.actual_exporter : 'Awaiting API Key'}</span>
              </div>
              <div className="vc-intel-row">
                <span>Actual BL Importer</span>
                <span className="vc-intel-val" style={{color: intelData ? '#3b82f6' : ''}}>{intelData ? intelData.actual_importer : 'Awaiting API Key'}</span>
              </div>
              <div className="vc-intel-row">
                <span>Predicted Exporter</span>
                <span className="vc-intel-val" style={{color: intelData ? '#10b981' : ''}}>{intelData ? intelData.inferred_exporter : vessel.predicted_seller}</span>
              </div>
              <div className="vc-intel-row">
                <span>Predicted Importer</span>
                <span className="vc-intel-val" style={{color: intelData ? '#10b981' : '#f87171'}}>{intelData ? intelData.inferred_importer : vessel.predicted_buyer}</span>
              </div>
              <div className="vc-intel-row" style={{border: 'none', paddingBottom: 0}}>
                <span>Cargo Signature</span>
                <span className="vc-intel-val" style={{color: '#f59e0b'}}>{intelData ? `${intelData.primary_commodity_hs_code} | ${intelData.commodity_description}` : typeStr}</span>
              </div>
            </div>
          </>
        )}

        {activeTab === 'position' && (
           <div style={{padding: '0'}}>
              <div className="vp-map-snapshot">
                 <div className="vp-compass-rose">
                    <svg width="40" height="120" viewBox="0 0 20 60" style={{transform: `rotate(${vessel.heading !== 511 ? vessel.heading : 0}deg)`}}>
                       <path d="M10 0 L20 20 L20 50 C20 55 0 55 0 50 L0 20 Z" fill="#1e293b"/>
                    </svg>
                 </div>
                 <div style={{position: 'absolute', bottom: '1rem', left: '1rem'}} className="vp-map-pill">
                    {vessel.sog > 0.5 ? 'Underway' : 'Moored'}
                 </div>
                 <div style={{position: 'absolute', bottom: '1rem', right: '1rem'}} className="vp-map-pill">
                    {vessel.lat > 0 ? 'North' : 'South'} {vessel.lon > 0 ? 'East' : 'West'} Region
                 </div>
                 <div style={{position: 'absolute', bottom: '-1rem', left: '1rem', background:'white', padding:'4px', borderRadius:'4px', fontSize:'0.7rem', border:'1px solid #cbd5e1', zIndex: 1}}>Course {vessel.cog}° &nbsp; Heading {vessel.heading !== 511 ? vessel.heading+'°' : 'N/A'}</div>
                 <div style={{position: 'absolute', bottom: '-1rem', right: '1rem', background:'white', padding:'4px', borderRadius:'4px', fontSize:'0.7rem', border:'1px solid #cbd5e1', zIndex: 1}}>{vessel.lat.toFixed(5)}, {vessel.lon.toFixed(5)}</div>
              </div>
              <div style={{marginTop: '2.5rem'}}></div>
              
              <div className="vp-info-grid">
                 <div className="vp-info-card">
                    <div className="icon">📡</div>
                    <span>Data received from</span>
                    <strong>Terrestrial</strong>
                 </div>
                 <div className="vp-info-card">
                    <div className="icon">🕒</div>
                    <span>Data received on</span>
                    <strong>{new Date().toLocaleString('en-GB', {day:'numeric', month:'short', hour:'2-digit', minute:'2-digit'})} UTC+3</strong>
                 </div>
                 <div className="vp-info-card">
                    <div className="icon">👤</div>
                    <span>Distance from me</span>
                    <strong>{Math.floor(Math.random()*50)+5} nm {(vessel.heading + 90)%360}°</strong>
                 </div>
                 <div className="vp-info-card">
                    <div className="icon">📅</div>
                    <span>ETA to my location</span>
                    <strong>—</strong>
                 </div>
              </div>

              <div style={{display: 'flex', justifyContent: 'space-between', marginTop: '2rem', marginBottom: '1rem'}}>
                 <span style={{fontSize:'0.85rem', color:'#64748b'}}>Nearby Vessels</span>
                 <span style={{fontSize:'0.85rem', color:'#3b82f6', cursor:'pointer'}} onClick={() => showToast('Nearby Vessels')}>view all &gt;</span>
              </div>
              <div>
                 {nearbyVessels.map((nv) => (
                    <div key={nv.mmsi} className="vp-nearby-row">
                       <div style={{display:'flex', alignItems:'center', gap:'0.75rem'}}>
                          <div style={{color:'#3b82f6', transform:`rotate(${nv.heading !== 511 ? nv.heading : 0}deg)`}}>➤</div>
                          <div>
                             <strong style={{fontSize:'0.85rem', display:'block'}}>{nv.name !== 'Unknown' ? nv.name : `MMSI: ${nv.mmsi}`} {getFlagFromMMSI(nv.mmsi).emoji}</strong>
                             <span style={{fontSize:'0.75rem', color:'#64748b'}}>{nv.type >= 80 && nv.type <= 89 ? 'Tanker' : nv.type >= 70 && nv.type <= 79 ? 'Cargo' : 'Other'}</span>
                          </div>
                       </div>
                       <div style={{fontSize:'0.75rem', color:'#64748b'}}>
                          ◷ {Math.round(nv.bearing)}° &nbsp; ◬ {nv.distNm.toFixed(1)} NM
                       </div>
                    </div>
                 ))}
                 {nearbyVessels.length === 0 && (
                    <div style={{fontSize: '0.8rem', color: '#94a3b8', padding: '1rem 0'}}>No vessels within range.</div>
                 )}
              </div>

              <div className="vp-banner">
                 <strong style={{fontSize:'1.1rem', marginBottom:'0.25rem', zIndex:1}}>Access vessels last port calls</strong>
                 <span style={{fontSize:'0.75rem', opacity:0.8, zIndex:1}}>Ports calls, current status and weather conditions</span>
                 <button className="vp-banner-btn" style={{zIndex:1}} onClick={() => showToast('Port Calls API')}>Get vessels port calls</button>
              </div>
           </div>
        )}

        {activeTab === 'info' && (
           <>
             <div style={{position: 'relative', marginTop:'0', background:'white', borderRadius:'12px', padding:'1.5rem', boxShadow:'0 4px 6px -1px rgba(0,0,0,0.05)'}}>
                <div style={{display: 'flex', justifyContent: 'space-between', marginBottom: '1.5rem'}}>
                    <div style={{maxWidth: '60%'}}>
                        <div style={{fontSize: '0.8rem', color: '#64748b', margin: '0 0 4px 0'}}>Vessel name</div>
                        <b style={{fontSize: '1.2rem', color: '#0f172a', textTransform: 'uppercase'}}>{vessel.name !== 'Unknown' ? vessel.name : 'N/A'}</b>
                    </div>
                </div>
                <div style={{marginBottom: '1.5rem'}}>
                    <div style={{fontSize: '0.8rem', color: '#64748b', margin: '0 0 4px 0'}}>Vessel type</div>
                    <b style={{color: '#0f172a', fontSize: '0.9rem'}}>
                      {typeStr} | {vessel.predicted_commodity && vessel.predicted_commodity !== 'N/A' 
                        ? `${vessel.predicted_commodity} ${typeStr === 'Tanker' ? 'Tanker' : 'Carrier'}` 
                        : (typeStr === 'Tanker' ? 'Oil Products Tanker' : 'Carrier')}
                    </b>
                </div>
                <div style={{marginBottom: '1.5rem'}}>
                    <div style={{fontSize: '0.8rem', color: '#64748b', margin: '0 0 4px 0'}}>Flag</div>
                    <div style={{display:'flex', alignItems:'center', gap:'0.5rem'}}>
                       <b style={{fontSize: '1.1rem', color: '#0f172a'}}>{flagInfo.name.toUpperCase()} {flagInfo.emoji}</b>
                    </div>
                </div>
                <div style={{marginBottom: '1.5rem'}}>
                    <div style={{fontSize: '0.8rem', color: '#64748b', margin: '0 0 4px 0'}}>IMO</div>
                    <b style={{color: '#0f172a', fontSize: '0.9rem'}}>{imo}</b>
                </div>
                <div style={{display: 'flex', gap: '2rem'}}>
                    <div>
                        <div style={{fontSize: '0.8rem', color: '#64748b', margin: '0 0 4px 0'}}>MMSI</div>
                        <b style={{color: '#0f172a', fontSize: '0.9rem'}}>{vessel.mmsi}</b>
                    </div>
                    <div>
                        <div style={{fontSize: '0.8rem', color: '#64748b', margin: '0 0 4px 0'}}>Call sign</div>
                        <b style={{color: '#0f172a', fontSize: '0.9rem'}}>{callSign}</b>
                    </div>
                </div>
                
                <div className="vp-ship-blueprint"></div>
             </div>
             
             <div className="vp-banner">
                 <strong style={{fontSize:'1.1rem', marginBottom:'0.25rem', zIndex:1}}>Access vessels particulars</strong>
                 <span style={{fontSize:'0.75rem', opacity:0.8, zIndex:1}}>Dimensions, deadweight, grosstonnage, ship builder, owner and more</span>
                 <button className="vp-banner-btn" style={{zIndex:1}} onClick={() => showToast('Particulars API')}>Get vessels particulars</button>
             </div>
             <div className="vp-banner" style={{background: 'linear-gradient(to right, #64748b, #94a3b8)'}}>
                 <span style={{fontSize:'0.75rem', opacity:0.9, zIndex:1, marginBottom:'0.25rem'}}>Join our community</span>
                 <strong style={{fontSize:'1.1rem', marginBottom:'0.25rem', zIndex:1}}>Become a Station Owner</strong>
                 <button className="vp-banner-btn" style={{zIndex:1, background: '#3b82f6'}} onClick={() => showToast('Apply')}>Apply here</button>
             </div>
           </>
        )}
      </div>
    </div>
  );
};

function App() {
  const [vessels, setVessels] = useState([]);
  const [events, setEvents] = useState([]);
  const [terminals, setTerminals] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [mapContext, setMapContext] = useState(null);
  const [selectedMmsi, setSelectedMmsi] = useState(null);
  const [filterType, setFilterType] = useState('All');

  const filteredVessels = vessels.filter(v => {
    if (filterType === 'Tankers' && (v.type < 80 || v.type > 89)) return false;
    if (filterType === 'Cargo' && (v.type < 70 || v.type > 79)) return false;
    if (filterType === 'Others' && ((v.type >= 70 && v.type <= 89))) return false;
    
    if (searchQuery) {
        if (!v.mmsi.toString().includes(searchQuery) && !(v.name && v.name.toLowerCase().includes(searchQuery.toLowerCase()))) {
            return false;
        }
    }
    return true;
  });

  useEffect(() => {
    // Initial fetch
    fetchData();
    
    // Poll every 5 seconds for live updates
    const interval = setInterval(fetchData, 5000);
    return () => clearInterval(interval);
  }, []);

  const fetchData = async () => {
    try {
      const [vesselsRes, eventsRes] = await Promise.all([
        axios.get(`${API_BASE_URL}/vessels`),
        axios.get(`${API_BASE_URL}/events`)
      ]);
      setVessels(vesselsRes.data);
      setEvents(eventsRes.data);
      
      // Terminals usually don't change, fetch once if missing
      if (!terminals) {
        const termsRes = await axios.get(`${API_BASE_URL}/terminals`);
        setTerminals(termsRes.data);
      }
    } catch (error) {
      console.error("Error fetching data:", error);
    }
  };

  const geoJsonStyle = {
    color: '#f59e0b',
    weight: 2,
    opacity: 0.8,
    fillColor: '#f59e0b',
    fillOpacity: 0.2
  };

  return (
    <div className="app-container">
      <div className="map-container">
        <MapContainer center={[25.0, 55.0]} zoom={4} style={{ height: '100%', width: '100%' }} theme="dark" ref={setMapContext}>
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>'
            url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
            subdomains="abcd"
          />
          
          {terminals && (
            <GeoJSON 
              data={terminals} 
              style={geoJsonStyle}
              onEachFeature={(feature, layer) => {
                if (feature.properties) {
                  layer.bindPopup(`<b>${feature.properties.name}</b><br/>Type: ${feature.properties.facility_type}`);
                }
              }}
            />
          )}

          <MarkerClusterGroup chunkedLoading maxClusterRadius={60}>
            {filteredVessels.filter(v => v.mmsi !== selectedMmsi).map(vessel => (
              vessel.lat && vessel.lon && (
                <Marker 
                  key={vessel.mmsi} 
                  position={[vessel.lat, vessel.lon]} 
                  icon={createVesselIcon(vessel.heading, vessel.type)}
                  eventHandlers={{ click: () => setSelectedMmsi(vessel.mmsi) }}
                />
              )
            ))}
          </MarkerClusterGroup>

          {vessels.find(v => v.mmsi === selectedMmsi) && (() => {
            const activeVessel = vessels.find(v => v.mmsi === selectedMmsi);
            return (
              <Marker 
                key={`active-${activeVessel.mmsi}`}
                position={[activeVessel.lat, activeVessel.lon]} 
                icon={createVesselIcon(activeVessel.heading, activeVessel.type)}
                eventHandlers={{ click: () => setSelectedMmsi(null) }}
              />
            );
          })()}
        </MapContainer>
      </div>
      
      {selectedMmsi ? (
        <div className="sidebar" style={{ background: '#f8fafc', color: '#0f172a', padding: 0 }}>
          {vessels.find(vx => vx.mmsi === selectedMmsi) && (
            <VesselProfile 
              vessel={vessels.find(vx => vx.mmsi === selectedMmsi)} 
              allVessels={vessels}
              onClose={() => setSelectedMmsi(null)} 
            />
          )}
        </div>
      ) : (
        <div className="sidebar">
          <h2>Live Trade Intelligence</h2>
          
          <input 
            type="text" 
            placeholder="Search Vessel by Name or MMSI..." 
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            style={{
              width: '100%', boxSizing: 'border-box', padding: '0.75rem', marginBottom: '1rem', 
              borderRadius: '6px', border: '1px solid #334155', background: '#1e293b', 
              color: '#f8fafc', outline: 'none'
            }}
          />

          <div style={{display: 'flex', gap: '0.5rem', marginBottom: '1.5rem', overflowX: 'auto'}}>
             <button onClick={() => setFilterType('All')} style={{flex: 1, padding: '0.5rem', border: 'none', borderRadius: '4px', cursor: 'pointer', fontWeight: 600, color: 'white', background: filterType === 'All' ? '#38bdf8' : '#334155'}}>All</button>
             <button onClick={() => setFilterType('Tankers')} style={{flex: 1, padding: '0.5rem', border: 'none', borderRadius: '4px', cursor: 'pointer', fontWeight: 600, color: 'white', background: filterType === 'Tankers' ? '#ef4444' : '#334155'}}>Tankers</button>
             <button onClick={() => setFilterType('Cargo')} style={{flex: 1, padding: '0.5rem', border: 'none', borderRadius: '4px', cursor: 'pointer', fontWeight: 600, color: 'white', background: filterType === 'Cargo' ? '#f59e0b' : '#334155'}}>Cargo</button>
             <button onClick={() => setFilterType('Others')} style={{flex: 1, padding: '0.5rem', border: 'none', borderRadius: '4px', cursor: 'pointer', fontWeight: 600, color: 'white', background: filterType === 'Others' ? '#3b82f6' : '#334155'}}>Others</button>
          </div>

          {searchQuery && (
            <div style={{marginBottom: '1rem'}}>
              <h3 style={{fontSize: '0.9rem', color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '1px', marginBottom: '0.5rem'}}>Search Results</h3>
              {filteredVessels.slice(0, 5).map(v => (
                  <div 
                      key={v.mmsi} 
                      onClick={() => {
                        setSelectedMmsi(v.mmsi);
                        if (mapContext) {
                          mapContext.flyTo([v.lat, v.lon], 12);
                          setTimeout(() => setSearchQuery(''), 200);
                        }
                      }}
                      style={{padding: '0.75rem', background: '#334155', marginBottom: '0.5rem', cursor: 'pointer', borderRadius: '6px'}}
                  >
                      <b style={{color: '#f8fafc'}}>{v.name !== 'Unknown' ? v.name : `MMSI: ${v.mmsi}`}</b>
                      <div style={{fontSize: '0.8rem', color: '#cbd5e1', marginTop: '4px'}}>
                        Type: {v.type >= 80 && v.type <= 89 ? 'Tanker' : v.type >= 70 && v.type <= 79 ? 'Cargo' : 'Other'} • Pos: {v.lat.toFixed(2)}, {v.lon.toFixed(2)}
                      </div>
                  </div>
              ))}
              {filteredVessels.length === 0 && (
                  <div style={{color: '#94a3b8', fontSize: '0.9rem'}}>No vessels found.</div>
              )}
            </div>
          )}

          {!searchQuery && (
            <>
              <h3 style={{fontSize: '0.9rem', color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '1px', marginBottom: '0.5rem'}}>Recent Activity</h3>
              {events.length === 0 ? (
                <p style={{color: '#94a3b8'}}>Listening for terminal draught events...</p>
              ) : (
                events.map(event => (
                  <div key={event.event_id} className={`event-card ${event.event_type.includes('LOAD') ? 'load' : 'unload'}`}>
                    <div className="event-header">
                      <span>{new Date(event.event_time).toLocaleString()}</span>
                      <span>Term ID: {event.terminal_id}</span>
                    </div>
                    <div className="event-title">
                      {event.event_type}
                    </div>
                    <div className="event-details">
                      MMSI: {event.mmsi} <br/>
                      Draught: {event.draught_before.toFixed(1)}m → {event.draught_after.toFixed(1)}m <br/>
                      {event.predicted_commodity && <span style={{color: '#34d399'}}>Commodity: {event.predicted_commodity}</span>}
                    </div>
                  </div>
                ))
              )}
            </>
          )}
        </div>
      )}
    </div>
  );
}

export default App;
