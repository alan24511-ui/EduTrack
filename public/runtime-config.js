// Configuración pública de runtime. En Vercel se genera desde EDUTRACK_API_URL.
// `self` existe en ventanas y Service Workers.
;(function (scope) {
  scope.__EDUTRACK_CONFIG__ = {
    apiUrl: '',
    firebase: {
      apiKey: 'AIzaSyAYWlqlOmBRioRWOndS2GNC9VyS2Wutya0',
      authDomain: 'edutrack-171bc.firebaseapp.com',
      projectId: 'edutrack-171bc',
      storageBucket: 'edutrack-171bc.firebasestorage.app',
      messagingSenderId: '751301829193',
      appId: '1:751301829193:web:cb1fafc7a332ad225c9598',
      vapidKey: 'BO86r_H-9ykC9oDH_msmn9vLFBDgBPEbunklCOO8ytSJVY-YnZQQfoO2izF233KJohR50cGSjadMd28THaniWNs'
    }
  };
})(self);

