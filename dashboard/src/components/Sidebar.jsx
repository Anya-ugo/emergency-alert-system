

import React, { useEffect, useState } from 'react';
import { getCurrentUser } from '../api/user';
import styles from './Sidebar.module.css';
import logoImg from '../assets/emergency_logo.svg';

export default function Sidebar() {
  const [user, setUser] = useState(null);
  useEffect(() => {
    getCurrentUser().then(setUser).catch(() => setUser(null));
  }, []);
  return (
    <aside className={styles.sidebar}>
      <div className={styles.logo}>
        <img src={logoImg} alt="Emergency Logo" style={{width:56, height:56}} />
      </div>
      <div className={styles.brandName}>SafeCare Emergency</div>
      {user && (
        <div className={styles.userProfile} style={{margin:'24px 0 0 0', textAlign:'center'}}>
          <div style={{fontWeight:600, fontSize:'1.1rem', color:'#fff', marginBottom:4}}>
            {user.username}
          </div>
          <div style={{fontSize:'0.95rem', color:'#e0e7ff'}}>{user.email}</div>
        </div>
      )}
      <nav className={styles.navSection}>
        <div className={styles.navItem}>Alerts</div>
        <div className={styles.navItem}>Users</div>
        <div className={styles.navItem}>Notifications</div>
      </nav>
    </aside>
  );
}
