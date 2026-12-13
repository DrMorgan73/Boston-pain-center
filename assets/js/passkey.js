/* BPC Back Office passkey (Face / fingerprint) — browser ceremonies.
   Server: /api/bpc-passkey. Password + forgot remains the fallback. */
(function () {
  function b64url(buf) {
    var bytes = new Uint8Array(buf), s = '';
    bytes.forEach(function (b) { s += String.fromCharCode(b); });
    return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  }
  function unb64url(s) {
    var b64 = s.replace(/-/g, '+').replace(/_/g, '/');
    var pad = b64.length % 4 ? '='.repeat(4 - (b64.length % 4)) : '';
    var bin = atob(b64 + pad), bytes = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    return bytes.buffer;
  }
  function post(body) {
    return fetch('/api/bpc-passkey', {
      method: 'POST', headers: { 'content-type': 'application/json' },
      body: JSON.stringify(body)
    }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (d) {
        if (!r.ok) throw new Error(d.error || 'Passkey failed.');
        return d;
      });
    });
  }
  window.BpcPasskey = {
    login: function () {
      if (!window.PublicKeyCredential) return Promise.reject(new Error('Passkeys are not supported on this device.'));
      return post({ action: 'options-login' }).then(function (opts) {
        if (!opts.registered) throw new Error('No passkey is registered yet. Sign in with username and password, then register a passkey in the Back Office.');
        return navigator.credentials.get({
          publicKey: {
            challenge: unb64url(opts.challenge), rpId: opts.rpId,
            userVerification: 'required',
            allowCredentials: opts.allowCredentials.map(function (c) {
              return { id: unb64url(c.id), type: 'public-key' };
            })
          }
        });
      }).then(function (cred) {
        if (!cred) throw new Error('Passkey sign-in was cancelled.');
        return post({
          action: 'verify-login', credentialId: b64url(cred.rawId),
          authenticatorData: b64url(cred.response.authenticatorData),
          clientDataJSON: b64url(cred.response.clientDataJSON),
          signature: b64url(cred.response.signature)
        });
      });
    },
    register: function () {
      if (!window.PublicKeyCredential) return Promise.reject(new Error('Passkeys are not supported on this device.'));
      return post({ action: 'options-register' }).then(function (opts) {
        return navigator.credentials.create({
          publicKey: {
            challenge: unb64url(opts.challenge),
            rp: { id: opts.rpId, name: 'Boston Pain Center Back Office' },
            user: { id: unb64url(opts.userId), name: 'bpc-staff', displayName: 'BPC staff' },
            pubKeyCredParams: [{ type: 'public-key', alg: -7 }, { type: 'public-key', alg: -257 }],
            authenticatorSelection: { userVerification: 'required', residentKey: 'preferred' },
            attestation: 'none'
          }
        });
      }).then(function (cred) {
        if (!cred) throw new Error('Passkey registration was cancelled.');
        var pk = cred.response.getPublicKey ? cred.response.getPublicKey() : null;
        if (!pk) throw new Error('This browser cannot provide the passkey public key.');
        return post({
          action: 'verify-register',
          attestationObject: b64url(cred.response.attestationObject),
          clientDataJSON: b64url(cred.response.clientDataJSON),
          publicKey: b64url(pk),
          alg: cred.response.getPublicKeyAlgorithm ? cred.response.getPublicKeyAlgorithm() : -7
        });
      }).then(function (d) { return d.bpcPasskeyEnv; });
    }
  };
})();
