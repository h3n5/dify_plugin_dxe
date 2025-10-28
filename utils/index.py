import hashlib

def get_sign(url, app_key, app_secret, timestamp):
    # Build the same string as in JS
    sign_str = f"url={url}&app_key={app_key}&timestamp={timestamp}&app_secret={app_secret}"
    sign_str = sign_str.lower()

    # SHA1 hash (same as CryptoJS.SHA1)
    sha1_hash = hashlib.sha1(sign_str.encode('utf-8')).digest()

    # Convert to lowercase hex string (same as JS byte array to hex)
    hex_string = ''.join(f'{byte:02x}' for byte in sha1_hash)
    return hex_string