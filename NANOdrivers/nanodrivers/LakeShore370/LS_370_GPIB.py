from __future__ import (absolute_import, division, print_function)

import numpy as np
import pyvisa
import nanodrivers.visa_drivers.visa_dev as v


global_ls_address = 'GPIB0::5::INSTR'


class LakeShore(v.BaseVisa):
    """
    Class for Lake Shore 370.
    https://www.lakeshore.com/docs/default-source/product-downloads/manuals/370_manual.pdf?sfvrsn=6574e993_1
    Args:
        device_num: GPIB num (float) or full VISA address (string)
    """

    def __init__(self, device_num=global_ls_address):

        rm = pyvisa.ResourceManager()
        bridge = rm.open_resource(
            "ASRL4::INSTR",  # COM4 corresponds to ASRL4 in VISA
            baud_rate=9600,  # replace with the correct value if known
            data_bits=7,
            parity=pyvisa.constants.Parity.odd,
            stop_bits=pyvisa.constants.StopBits.one,
            timeout=5_000  # in milliseconds
        )

        super().__init__(device_num)
        self.channel_temp = np.full(20, np.nan)
        self.PID = np.array([np.nan, np.nan, np.nan])
        self.setpoint = np.nan
        print("🔌 LakeShore object created. Use LS.read_status() to query device safely.")

    def read_status(self):
        try:
            print("✅ Querying device IDN:", self.idn())
        except Exception as e:
            print("⚠️ Could not query IDN:", e)

        for ch in [1, 2, 3, 4, 5, 6]:
            try:
                t = self.get_temp(ch)
                print(f"T{ch} =", t, "K")
            except Exception as e:
                print(f"⚠️ Could not read temperature from channel {ch}:", e)

        try:
            pid = self.get_PID()
            print("PID =", pid)
        except Exception as e:
            print("⚠️ Could not read PID:", e)

        try:
            sp = self.get_setpoint()
            self.setpoint = sp
            print("Setpoint =", sp, "K")
        except Exception as e:
            print("⚠️ Could not read setpoint:", e)


    def dump(self, print_it=False):
        """
        Return all attributes of the class
        """
        list_of_att = dict()
        for attribute, value in self.__dict__.items():
            list_of_att[attribute] = value
            if print_it:
                print(attribute, '=', value)
            if isinstance(value, (pyvisa.resources.tcpip.TCPIPInstrument,
                                  pyvisa.resources.gpib.GPIBInstrument,
                                  pyvisa.resources.serial.SerialInstrument)):
                list_of_att[attribute] = str(value)
        return list_of_att

    def _clean_response(self, resp):
        """Helper: strip whitespace and control chars"""
        if resp is None:
            return ""
        return resp.strip().replace("\r", "").replace("\n", "")

    def get_temp(self, channel: int):
        """
        Get temperature of specific channel
        Args:
            channel: channel number [1..6]
        Returns: temperature in K (float) or None if fail
        """
        channel = int(channel)
        try:
            resp = self.query(f"RDGK? {channel}")
            resp = self._clean_response(resp)
            if resp == "":
                print(f"⚠️ No response for channel {channel}")
                return None
            value = float(resp)
            self.channel_temp[channel - 1] = value
            return value
        except Exception as e:
            print(f"⚠️ Could not read temperature from channel {channel}: {e}")
            return None

    def get_PID(self):
        """
        Get PID control parameters
        Returns: [P,I,D] as numpy array
        """
        try:
            resp = self.query("PID?")
            resp = self._clean_response(resp)
            parts = resp.split(",")
            self.PID = np.array([float(x) for x in parts])
            return self.PID
        except Exception as e:
            print(f"⚠️ Could not read PID: {e}")
            return None

    def get_setpoint(self):
        """
        Get current setpoint in K
        """
        try:
            resp = self.query("SETP?")
            resp = self._clean_response(resp)
            return float(resp)
        except Exception as e:
            print(f"⚠️ Could not read setpoint: {e}")
            return None

    def set_setpoint(self, set_temp):
        """
        Set temperature setpoint
        """
        try:
            self.write(f"SETP {set_temp}")
        except Exception as e:
            print(f"⚠️ Could not set setpoint: {e}")

    def set_PID(self, P, I, D):
        """
        Set PID control parameters
        """
        try:
            self.write(f"PID {P},{I},{D}")
        except Exception as e:
            print(f"⚠️ Could not set PID: {e}")

    def adjust_PID(self):
        """
        Adjust PID based on current setpoint
        """
        current_temp = self.get_setpoint()
        if current_temp is None:
            return

        P, I, D = 20, 0, 0
        if current_temp <= 0.5:
            P, I, D = 20, 0.1, 2
        elif 1.6 <= current_temp <= 1.9:
            P, I, D = 20, 3, 2
        elif 1.9 < current_temp <= 2.1:
            P, I, D = 20, 4, 2
        elif 2.1 < current_temp <= 2.3:
            P, I, D = 8, 4, 6
        elif 2.3 < current_temp <= 2.7:
            P, I, D = 30, 5, 20
        elif 2.7 < current_temp <= 2.9:
            P, I, D = 5, 1, 2
        elif 2.9 < current_temp <= 3.2:
            P, I, D = 38, 2, 8
        elif 3.2 < current_temp <= 6:
            P, I, D = 30, 4, 5

        self.set_PID(P, I, D)
        print(f"PID param updated to {P},{I},{D}")
