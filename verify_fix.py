try:
    from controller import Controller
    print("Import successful.")
    c = Controller()
    print("Controller instantiated successfully.")
    if c.volume is None:
        print("Audio control is disabled (expected behavior on this machine).")
    else:
        print("Audio control is enabled.")
except Exception as e:
    print(f"FAILED: {e}")
