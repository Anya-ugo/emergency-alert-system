
import React, { useEffect, useState } from 'react';
import { fetchNotifications } from '../api';


export default function NotificationList() {
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchNotifications()
      .then(setNotifications)
      .catch(setError)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div>Loading notifications...</div>;
  if (error) return <div style={{color:'red'}}>Error: {error.message}</div>;

  return (
    <div style={{minWidth:0}}>
      <h2 style={{marginTop:0, marginBottom:24, fontSize:'1.25rem', color:'#312e81', letterSpacing:0.5}}>Notifications</h2>
      <div style={{overflowX:'auto'}}>
        <table style={{width:'100%', borderCollapse:'collapse', fontSize:'1.02rem', background:'#fff', borderRadius:12, boxShadow:'0 1px 8px rgba(49,46,129,0.04)'}}>
          <thead style={{background:'#818cf8', color:'#fff'}}>
            <tr>
              <th style={{padding:'10px 8px'}}>ID</th>
              <th style={{padding:'10px 8px'}}>Type</th>
              <th style={{padding:'10px 8px'}}>User</th>
              <th style={{padding:'10px 8px'}}>Alert</th>
              <th style={{padding:'10px 8px'}}>Time</th>
              <th style={{padding:'10px 8px'}}>Message</th>
              <th style={{padding:'10px 8px'}}>Read</th>
            </tr>
          </thead>
          <tbody>
            {notifications.map(n => (
              <tr key={n.id} style={{borderBottom:'1px solid #e0e7ff'}}>
                <td style={{padding:'8px 6px'}}>{n.id}</td>
                <td style={{padding:'8px 6px'}}>{n.type}</td>
                <td style={{padding:'8px 6px'}}>{typeof n.user === 'object' ? n.user.username : n.user}</td>
                <td style={{padding:'8px 6px'}}>{n.alert || '-'}</td>
                <td style={{padding:'8px 6px'}}>{new Date(n.created_at).toLocaleString()}</td>
                <td style={{padding:'8px 6px'}}>{n.message || '-'}</td>
                <td style={{padding:'8px 6px'}}>{n.read ? 'Yes' : 'No'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
