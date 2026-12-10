import numpy as np
from numpy import *
import os
from ctypes import *

import nanodrivers.visa_drivers.visa_dev as v
import nanodrivers.visa_drivers.global_settings as gs

global_awg_address = gs.awg_address


class AWG(v.BaseVisa):
    """
        Class for Agilent Technologies, 33510B, Arbitrary Waveform Generator

        Args:
            device_num:
                GPIB num (float) or full device address (string)

    """

    def __int__(self, device_num=global_awg_address):
        super().__int__(device_num)

    def set_freq(self, channel, frequency):
        """
        Set the output frequency of the signal generator.

        Args:
            channel (int or str): Output channel number.
            frequency (float): Desired frequency in Hz.

        Returns:
            None
        """
        command = f"SOUR{channel}:FREQ {frequency}"
        self.write(command)

    def set_voltage(self, channel, voltage):
        """
        Set the output voltage amplitude of the HP 33120A function generator.

        Args:
            channel (int or str): Output channel (usually 1 for HP 33120A)
            voltage (float): Desired voltage amplitude in volts (e.g., 2.0 for 2 Vpp)

        Returns:
            None
        """

        command = f"SOUR{channel}:VOLT {voltage}"
        self.write(command)

