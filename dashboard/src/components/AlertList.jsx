import React, { useEffect, useState, useRef } from 'react';
import { fetchAlerts } from '../api';
import { saveSuggestion, loadSuggestions } from '../utils/suggestions';
import { saveSuggestionToBackend, fetchSuggestionsFromBackend } from '../api/suggestions';

function AlertList() {
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [suggestions, setSuggestions] = useState(loadSuggestions());
  const audioRef = useRef(null);
  const prevAlertIds = useRef([]);
  const [syncing, setSyncing] = useState(false);

  // Fetch alerts, play sound if new, and load suggestions from backend
  useEffect(() => {
    let mounted = true;
    fetchAlerts()
      .then(data => {
        if (mounted) {
          console.log('Fetched alerts:', data);
          setAlerts(data);
          // Play sound if new alert
          const newIds = data.map(a => a.id);
          if (prevAlertIds.current.length && newIds[0] !== prevAlertIds.current[0]) {
            if (audioRef.current) audioRef.current.play();
          }
          prevAlertIds.current = newIds;
        }
      })
      .catch(setError)
      .finally(() => setLoading(false));
    // Load suggestions from backend
    fetchSuggestionsFromBackend().then(sgs => {
      const map = {};
      sgs.forEach(s => { map[s.alert] = s.suggestion; });
      setSuggestions(map);
    }).catch(() => {});
    // Poll every 10s for new alerts
    const interval = setInterval(() => {
      fetchAlerts().then(data => {
        setAlerts(data);
        const newIds = data.map(a => a.id);
        if (prevAlertIds.current.length && newIds[0] !== prevAlertIds.current[0]) {
          if (audioRef.current) audioRef.current.play();
        }
        prevAlertIds.current = newIds;
      });
    }, 10000);
    return () => { mounted = false; clearInterval(interval); };
  }, []);

  const handleSuggest = (alertId, value) => {
    setSuggestions(s => {
      const updated = { ...s, [alertId]: value };
      saveSuggestion(alertId, value);
      return updated;
    });
    setSyncing(true);
    saveSuggestionToBackend(alertId, value).catch(() => {}).finally(() => setSyncing(false));
  };

  if (loading) return <div>Loading alerts...</div>;
  if (error) return <div style={{color:'red'}}>Error: {error.message}</div>;

  return (
    <div style={{minWidth:0}}>
      <audio ref={audioRef} src="/assets/alert_sound.mp3" preload="auto" />
      <h2 style={{marginTop:0, marginBottom:24, fontSize:'1.5rem', color:'#312e81', letterSpacing:0.5}}>Alerts</h2>
      {syncing && <div style={{color:'#6366f1', fontSize:'0.95rem'}}>Syncing suggestions...</div>}
      <div style={{overflowX:'auto'}}>
        <table style={{width:'100%', borderCollapse:'collapse', fontSize:'1.05rem', background:'#fff', borderRadius:12, boxShadow:'0 1px 8px rgba(49,46,129,0.04)'}}>
          <thead style={{background:'#6366f1', color:'#fff'}}>
            <tr>
              <th style={{padding:'10px 8px'}}>ID</th>
              <th style={{padding:'10px 8px'}}>User</th>
              <th style={{padding:'10px 8px'}}>Type</th>
              <th style={{padding:'10px 8px'}}>Time</th>
              <th style={{padding:'10px 8px'}}>Location</th>
              <th style={{padding:'10px 8px'}}>Message</th>
              <th style={{padding:'10px 8px'}}>Suggested Action</th>
            </tr>
          </thead>
          <tbody>
            {alerts.map(alert => (
              <tr key={alert.id} style={{borderBottom:'1px solid #e0e7ff'}}>
                <td style={{padding:'8px 6px'}}>{alert.id}</td>
                <td style={{padding:'8px 6px'}}>{alert.username || alert.user || '-'}</td>
                <td style={{padding:'8px 6px'}}>{alert.type}</td>
                <td style={{padding:'8px 6px'}}>{new Date(alert.timestamp).toLocaleString()}</td>
                <td style={{padding:'8px 6px'}}>{alert.latitude && alert.longitude ? `${alert.latitude}, ${alert.longitude}` : '-'}</td>
                <td style={{padding:'8px 6px'}}>{alert.message || '-'}</td>
                <td style={{padding:'8px 6px', minWidth:200}}>
                  {/* Show backend suggested action if available */}
                  {alert.suggested_action ? (
                    <div style={{marginBottom: 8, padding: '6px 8px', background: '#f0f9ff', borderRadius: 6, fontSize: '0.95rem', color: '#1e40af'}}>
                      {alert.suggested_action}
                    </div>
                  ) : null}
                  {/* Allow manual override/addition */}
                  <input
                    type="text"
                    placeholder="Add custom note..."
                    value={suggestions[alert.id] || ''}
                    onChange={e => handleSuggest(alert.id, e.target.value)}
                    style={{width:'100%', padding:'4px 8px', borderRadius:6, border:'1px solid #e0e7ff', fontSize: '0.9rem'}}
                  />
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

export default AlertList;
