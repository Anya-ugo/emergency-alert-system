
import React, { useEffect, useState } from 'react';
import { fetchUsers } from '../api';


export default function UserList() {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchUsers()
      .then(setUsers)
      .catch(setError)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div>Loading users...</div>;
  if (error) return <div style={{color:'red'}}>Error: {error.message}</div>;

  return (
    <div style={{minWidth:0}}>
      <h2 style={{marginTop:0, marginBottom:24, fontSize:'1.25rem', color:'#312e81', letterSpacing:0.5}}>Carers/Users</h2>
      <div style={{overflowX:'auto'}}>
        <table style={{width:'100%', borderCollapse:'collapse', fontSize:'1.02rem', background:'#fff', borderRadius:12, boxShadow:'0 1px 8px rgba(49,46,129,0.04)'}}>
          <thead style={{background:'#818cf8', color:'#fff'}}>
            <tr>
              <th style={{padding:'10px 8px'}}>ID</th>
              <th style={{padding:'10px 8px'}}>Username</th>
              <th style={{padding:'10px 8px'}}>Email</th>
            </tr>
          </thead>
          <tbody>
            {users.map(user => (
              <tr key={user.id} style={{borderBottom:'1px solid #e0e7ff'}}>
                <td style={{padding:'8px 6px'}}>{user.id}</td>
                <td style={{padding:'8px 6px'}}>{user.username}</td>
                <td style={{padding:'8px 6px'}}>{user.email}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
