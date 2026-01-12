// [firebase-messaging-sw.js]
// This is required for Firebase Messaging on web.
importScripts('https://www.gstatic.com/firebasejs/10.7.0/firebase-app.js');
importScripts('https://www.gstatic.com/firebasejs/10.7.0/firebase-messaging.js');

firebase.initializeApp({
  //apiKey: "AIzaSyAnddVUxyCKlPWZ3WGfx7dGm5YFa2_6nl0",
  apiKey: "AIzaSyDk4dL2LPRiNLV0uaMRQAxvRvIJ1XMKcPA",
  authDomain: "emergency-alert-app-e6269.firebaseapp.com",
  projectId: "emergency-alert-app-e6269",
  storageBucket: "emergency-alert-app-e6269.appspot.com",
  messagingSenderId: "487767352911",
  appId: "1:487767352911:web:ff1dd1dcf340921169ec3a",
  measurementId: "G-9L1KCNM1CG"
});

const messaging = firebase.messaging();

// Optionally handle background messages
messaging.onBackgroundMessage(function(payload) {
  console.log('[firebase-messaging-sw.js] Received background message ', payload);
  // Customize notification here
  self.registration.showNotification(payload.notification.title, {
    body: payload.notification.body,
    icon: '/icons/Icon-192.png'
  });
});
