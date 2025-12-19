import psutil
import asyncio
import time
import os
from meross_iot.http_api import MerossHttpClient
from meross_iot.manager import MerossManager

EMAIL = 
PASSWORD = 

async def off():
    # Setup the HTTP client API from user-password
    http_api_client = await MerossHttpClient.async_from_user_password(api_base_url='https://iotx-ap.meross.com', email=EMAIL, password=PASSWORD)

    # Setup and start the device manager
    manager = MerossManager(http_client=http_api_client)
    await manager.async_init()

    # Retrieve all the MSS310 devices that are registered on this account
    await manager.async_device_discovery()
    plugs = manager.find_devices(device_type="mss310")

    if len(plugs) < 1:
        print("No MSS310 plugs found...")
    else:
        dev = plugs[0]

        # Update device status: this is needed only the very first time we play with this device (or if the
        #  connection goes down)
        await dev.async_update()

        print(f"Turing off {dev.name}")
        await dev.async_turn_off(channel=0)
        print("Waiting a bit before logging out")
        await asyncio.sleep(5)

    manager.close()
    await http_api_client.async_logout()



async def on():
    # Setup the HTTP client API from user-password
    http_api_client = await MerossHttpClient.async_from_user_password(api_base_url='https://iotx-ap.meross.com', email=EMAIL, password=PASSWORD)

    # Setup and start the device manager
    manager = MerossManager(http_client=http_api_client)
    await manager.async_init()

    # Retrieve all the MSS310 devices that are registered on this account
    await manager.async_device_discovery()
    plugs = manager.find_devices(device_type="mss310")

    if len(plugs) < 1:
        print("No MSS310 plugs found...")
    else:
        dev = plugs[0]

        # Update device status: this is needed only the very first time we play with this device (or if the
        #  connection goes down)
        await dev.async_update()

        print(f"Turning on {dev.name}...")
        await dev.async_turn_on(channel=0)
        print("Waiting a bit before logging out")
        await asyncio.sleep(5)

    manager.close()
    await http_api_client.async_logout()

def check():
    battery = psutil.sensors_battery()
    plugged = battery.power_plugged
    percent = battery.percent
    return plugged, percent

if __name__ == '__main__':
    while True:
        x, y = check()
        plg = "Plugged In" if x else "Not Plugged In"
        prst = str(y) +" % | " + plg
        print(prst, end='\r')
        if not x and y <= 12:
            print("starting charging")
            if os.name == 'nt':
                asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
            loop = asyncio.get_event_loop()
            loop.run_until_complete(on())
            loop.stop()
        if x and y >= 59:
            print("stopping charging")
            if os.name == 'nt':
                asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
            loop = asyncio.get_event_loop()
            loop.run_until_complete(off())
            loop.stop()
        for xx in range(60,0,-1):
            print(str(y) +" % | " + plg + f" | rechecking in {xx} seconds", end=' \r')
            time.sleep(1)