from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

try:
    print("Attempting to get speakers...")
    devices = AudioUtilities.GetSpeakers()
    print(f"Devices object: {devices}")
    print(f"Dir devices: {dir(devices)}")
    
    # Check if it has an underlying interface
    if hasattr(devices, 'interface'):
        print("Found interface attribute.")
        # Try to activate from interface if possible, but Activate is usually on the device
        
    # Maybe it's a list?
    # print(f"Type: {type(devices)}")

except Exception as e:
    print(f"Caught exception: {e}")
