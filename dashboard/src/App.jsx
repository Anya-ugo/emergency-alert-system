import React from 'react';
import AlertList from './components/AlertList';
import UserList from './components/UserList';
import NotificationList from './components/NotificationList';
import LoginForm from './components/LoginForm';
import RegisterForm from './components/RegisterForm';
import PasswordResetForm from './components/PasswordResetForm';
import { logout } from './api';
import { useState, useEffect } from 'react';
import loginActionsStyles from './components/LoginActions.module.css';
import dashboardStyles from './components/DashboardLayout.module.css';
import Sidebar from './components/Sidebar';

function App() {
  const [loggedIn, setLoggedIn] = useState(false); // Start with false to always show login first
  const [showRegister, setShowRegister] = useState(false);
  const [showReset, setShowReset] = useState(false);
  const [userProfile, setUserProfile] = useState(null);
  const [isCheckingAuth, setIsCheckingAuth] = useState(true);

  // Check authentication status on mount
  useEffect(() => {
    const checkAuth = async () => {
      const token = localStorage.getItem('token');
      const storedLoggedIn = localStorage.getItem('loggedIn') === '1';
      
      if (token && storedLoggedIn) {
        try {
          // Verify the token is still valid by fetching user profile
          const response = await fetch('http://localhost:8000/api/profile/', {
            headers: { 'Authorization': `Token ${token}` }
          });
          
          if (response.ok) {
            const profile = await response.json();
            if (profile.can_access_dashboard) {
              setUserProfile(profile);
              setLoggedIn(true);
            } else {
              // User doesn't have dashboard access
              localStorage.removeItem('token');
              localStorage.removeItem('loggedIn');
              localStorage.removeItem('userProfile');
            }
          } else {
            // Token is invalid
            localStorage.removeItem('token');
            localStorage.removeItem('loggedIn');
            localStorage.removeItem('userProfile');
          }
        } catch (error) {
          console.error('Auth check failed:', error);
          localStorage.removeItem('token');
          localStorage.removeItem('loggedIn');
          localStorage.removeItem('userProfile');
        }
      }
      setIsCheckingAuth(false);
    };

    checkAuth();
  }, []);

  const handleLoginSuccess = () => {
    const profile = JSON.parse(localStorage.getItem('userProfile') || '{}');
    setUserProfile(profile);
    setLoggedIn(true);
    setShowRegister(false);
    setShowReset(false);
  };

  const handleLogout = async () => {
    await logout();
    setLoggedIn(false);
    setUserProfile(null);
    setShowRegister(false);
    setShowReset(false);
  };

  // Show loading while checking authentication
  if (isCheckingAuth) {
    return (
      <div style={{minHeight:'100vh',width:'100vw',display:'flex',alignItems:'center',justifyContent:'center',background:'#fcfcfe'}}>
        <div style={{textAlign:'center'}}>
          <div style={{fontSize:'18px', marginBottom:'10px'}}>Loading...</div>
          <div style={{fontSize:'14px', color:'#666'}}>Checking authentication...</div>
        </div>
      </div>
    );
  }

  if (!loggedIn) {
    return (
      <div style={{minHeight:'100vh',width:'100vw',display:'flex',alignItems:'center',justifyContent:'center',background:'#fcfcfe'}}>
        <div style={{width:400,display:'flex',flexDirection:'column',alignItems:'center'}}>
          {showRegister ? (
            <>
              <RegisterForm onRegister={() => { setShowRegister(false); }} />
              <div style={{textAlign:'center'}}>
                <button onClick={() => setShowRegister(false)} style={{marginTop:8}}>Back to Login</button>
              </div>
            </>
          ) : showReset ? (
            <>
              <PasswordResetForm onReset={() => { setShowReset(false); }} />
              <div style={{textAlign:'center'}}>
                <button onClick={() => setShowReset(false)} style={{marginTop:8}}>Back to Login</button>
              </div>
            </>
          ) : (
            <>
              <LoginForm onLogin={handleLoginSuccess} />
              <div className={loginActionsStyles.loginActions}>
                <button className={loginActionsStyles.loginActionBtn} onClick={() => setShowRegister(true)}>Register</button>
                <button className={loginActionsStyles.loginActionBtn} onClick={() => setShowReset(true)}>Forgot Password?</button>
              </div>
            </>
          )}
        </div>
      </div>
    );
  }

  return (
    <div style={{display:'flex', minHeight:'100vh', width:'100vw', background:'linear-gradient(135deg, #f8fafc 0%, #e0e7ff 100%)'}}>
      <Sidebar />
      <main style={{flex:1, marginLeft:250, minHeight:'100vh', width:'100%', display:'flex', flexDirection:'column'}}>
        <div className={dashboardStyles.header} style={{marginLeft:0}}>
          <div>
            <h1 className={dashboardStyles.title}>Emergency Alerts Dashboard</h1>
            {userProfile && (
              <p style={{margin:0, fontSize:'14px', opacity:0.8}}>
                Welcome, {userProfile.first_name || userProfile.username} 
                {userProfile.user_type !== 'student' && ` (${userProfile.user_type})`}
                {userProfile.is_superuser && ' - Superuser'}
              </p>
            )}
          </div>
          <button className={dashboardStyles.logoutBtn} onClick={handleLogout}>Logout</button>
        </div>
        <div className={dashboardStyles.dashboardGrid} style={{marginLeft:0}}>
          <div className={dashboardStyles.section} style={{minWidth:0}}>
            <AlertList />
          </div>
          <div style={{display:'flex', flexDirection:'column', gap:'32px', minWidth:0}}>
            <div className={dashboardStyles.section} style={{marginBottom:0, minWidth:0}}>
              <UserList />
            </div>
            <div className={dashboardStyles.section} style={{marginBottom:0, minWidth:0}}>
              <NotificationList />
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;
