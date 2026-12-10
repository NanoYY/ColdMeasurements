import pyvisa
import numpy as np

class BaseVisa:
    def __init__(self, device_address, baud_rate=None, data_bits=None, parity=None, stop_bits=None, timeout=5000):
        self.device_address = device_address
        self.baud_rate = baud_rate
        self.data_bits = data_bits
        self.parity = parity
        self.stop_bits = stop_bits
        self.timeout = timeout

        self.rm = pyvisa.ResourceManager()
        self.device = None
        self.open_device()

    def open_device(self):
        # Закрываем, если было открыто
        if self.device:
            try:
                self.device.close()
            except:
                pass
            self.device = None

        if str(self.device_address).upper().startswith("ASRL"):  # RS232
            self.device = self.rm.open_resource(
                self.device_address,
                baud_rate=self.baud_rate or 9600,
                data_bits=self.data_bits or 8,
                parity=getattr(pyvisa.constants.Parity, (self.parity or "none").lower()),
                stop_bits=self.stop_bits or pyvisa.constants.StopBits.one,
                timeout=self.timeout
            )
        else:  # GPIB или TCPIP
            self.device = self.rm.open_resource(
                self.device_address,
                timeout=self.timeout
            )

    def write(self, cmd_str):
        try:
            self.device.write(cmd_str)
        except pyvisa.VisaIOError as e:
            print("Unable to write to device:", e)

    def read(self):
        try:
            return self.device.read()
        except pyvisa.VisaIOError as e:
            print("Unable to read from device:", e)
            return ""

    def query(self, cmd_str):
        try:
            return self.device.query(cmd_str)
        except pyvisa.VisaIOError as e:
            print("Unable to query device:", e)
            return ""

    def close(self):
        if self.device:
            try:
                self.device.close()
            except:
                pass
            self.device = None
