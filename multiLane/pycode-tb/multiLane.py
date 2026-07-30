import sys      # sys.maxsize
import os       # os.path
import ctypes   # DLL types marshalling
import time     # time.sleep
from pymlbertapi import pymlbertmgr
import csv
import os
import time
from datetime import datetime

def main():
    """Main function."""
    #creates Instance     
    mlbert = pymlbertmgr.mlbertmgr()
    #try:
    NB_CHANNELS = 8
    # Connects to device before initializing the instance
    # Edit IPADDRESS of your Instance
    IPADDRESS = "172.14.100.141"
    APPLYCONFIG = True
    SUCCESS =  mlbert.mlbertmgr_openConnection(IPADDRESS)
    if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
        raise Exception("Failed to connect to %s!" % IPADDRESS, " : ", SUCCESS)
    print ("Connected")

    #Initialize instance 
    SAVE_CONFIG = ''
    SAVE_BATHTUB = ''
    SAVE_EYE = ''
    SAVE_BATHTUB_ENABLE = 0
    SAVE_EYE_ENABLE = 0
    T_PARAMS = pymlbertmgr.InstanceParams(SAVE_CONFIG, SAVE_BATHTUB, SAVE_EYE, SAVE_BATHTUB_ENABLE, SAVE_EYE_ENABLE)
    SUCCESS =  mlbert.mlbertmgr_initializeInstance(T_PARAMS)
    if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
        raise Exception("Failed to initialize Instance ! : ", SUCCESS)
    print ("Instance initialized")
    mlbert.mlbertmgr_enableMonitor(0) #Turn off all monitor flags
##################################################################################################################################################
#Test Flow 1: Get Board information of any BERT

    #Get Board Info
    INFO = ctypes.pointer(pymlbertmgr.Board_Info())              
    SUCCESS = mlbert.mlbertmgr_getInfo(INFO)
    if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
        raise Exception("Failed to retrieve Board Info! : ", SUCCESS)
    print ("Board Info is: ")
        

        #Get Board Info
    INFO = ctypes.pointer(pymlbertmgr.Board_Info())              
    SUCCESS = mlbert.mlbertmgr_getInfo(INFO)
    if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
        raise Exception("Failed to retrieve Board Info! : ", SUCCESS)
    print ("Board Info is: ")
       
 
    #Print out Board Info.
    for fields in INFO[0]._fields_:
        if((fields[0] == 'ipAddress') | (fields[0] == 'Mask') | (fields[0] == 'Gateway')):
            hexadr = getattr(INFO[0], fields[0])
            stradr = '' + str(( hexadr & 0xff))
            for i in range(3):
                hexadr = hexadr >> 8
                stradr = str((hexadr & 0xff)) + '.' + stradr
            print('\t', fields[0], ': ', stradr)
 
        elif(fields[0] == 'MAC'):
            hexadr = getattr(INFO[0], fields[0])
            stradr = '' + str(hex(hexadr & 0xff)[2:])
            for i in range(5):
                hexadr = hexadr>>8
                stradr = str(hex(hexadr & 0xff) [2:] + '-' + stradr)
            print('\t', fields[0], ': ', stradr)
               
        elif(fields[0] == 'SN'):
            SNSTR = ''
            for i in range(10):
                SNSTR = SNSTR + " " + str(hex(getattr(INFO[0], fields[0])[i]))
            print('\t', fields[0], ': ', SNSTR)
        elif(fields[0] == 'HWRev'):
            hexadr = getattr(INFO[0], fields[0])
            print('\t', fields[0], ': ', hexadr>>8, ".", hexadr&0xf)
        elif(fields[0] == 'FWRev'):
            hexadr = getattr(INFO[0], fields[0])
            print('\t', fields[0], ': ', hexadr>>16, ".", hexadr>>8 & 0xff , ".", hexadr&0xff)
        elif(fields[0] == 'adapterType'):
            if(INFO[0].isAdapterMode == True):
                print('\t', fields[0], ': ', pymlbertmgr.ADAPTER_TYPE(getattr(INFO[0], fields[0])))
        else:
            print('\t', fields[0], ': ', getattr(INFO[0], fields[0]))
# ##################################################################################################################################################
# #Test Flow 2: Configure Clock Settings
       
#         APPLYCONFIG = False    # Configurations are cashed in the instrument's memory. Enable APPLYCONFIG for the last call of the flow to trigger the configuration of the instrument

#         # Edit parameters for your instance
#         # Clock Source
#         CLOCKSOURCE = pymlbertmgr.BERTMGR_CLOCKSOURCE.BERTMGR_INTERNALCLKSRC
#         # Output Clock Mode
#         CLOCKMODE = pymlbertmgr.BERTMGR_CLOCKMODE.BERTMGR_REFCLK
#         # Monitor Divider
#         DIVIDER = pymlbertmgr.BERTMGR_MONITORDIVIDER.BERTMGR_MONITOR_DIV8
#         # CDR Divider
#         CDRDIVIDER = pymlbertmgr.BERTMGR_CDRDIVIDER.BERTMGR_CDR_DIV32
           
#         #Set ClockSource 
#         SUCCESS =  mlbert.mlbertmgr_setClockSource(CLOCKSOURCE, APPLYCONFIG)
#         if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
#             raise Exception("Failed to set ClockSource! : ", SUCCESS)
#         print ("ClockSource is set !")
        
#         #Set ClockMode
#         SUCCESS =  mlbert.mlbertmgr_setClockMode(CLOCKMODE, APPLYCONFIG)
#         if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
#             raise Exception("Failed to set ClockMode! : ", SUCCESS)
#         print ("ClockMode is set !")

#         #Clock Divider
#         #Set Monitor Divider
#         SUCCESS =  mlbert.mlbertmgr_setMonitorDivider(DIVIDER, APPLYCONFIG)
#         if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
#             raise Exception("Failed to set Monitor Divider! : ", SUCCESS)
#         print ("Monitor Divider is set !")
#         """
#         #Set CDR Divider. Check the table of features for compatibility with the BERT
#         SUCCESS =  mlbert.mlbertmgr_setCDRDivider(CDRDIVIDER, APPLYCONFIG)
#         if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
#             raise Exception("Failed to set CDR Divider! : ", SUCCESS)
#         print ("CDR Divider is set !")"""
        
# ##################################################################################################################################################
# #Test Flow 3: Configure LineRate, Coding and Amplitude Levels

#         # Eye Mode
        EYEMODE  = pymlbertmgr.BERTMGR_SIGMODULATION.BERTMGR_PAM4
#         # Tx Taps Mode
    TAPSMODE = pymlbertmgr.BERTMGR_TAPSMODE.BERTMGR_3TAPS
#         # Line Rate (Gbaud)
    LINERATE = 10
#         #FEC MODE
    FECMODE = pymlbertmgr.BERTMGR_FECMODE.BERTMGR_FECDISABLED
#         #FEC PATTERN
    FECPATTERN = pymlbertmgr.BERTMGR_FECPATTERN.FECPATTERN_DISABLED
#         # Creates PatternConfig initial struct
    TXPATTERN = pymlbertmgr.PatternConfig()
#         # Tx Pattern
    TXPATTERN.pattern = pymlbertmgr.BERTMGR_PATTERNTYPE.BERTMGR_PRBS31
#         # Tx Invertion
    TXPATTERN.invert = False
#         # Creates PatternConfig initial struct
    RXPATTERN = pymlbertmgr.PatternConfig()
#         # Rx pattern
    RXPATTERN.pattern = pymlbertmgr.BERTMGR_PATTERNTYPE.BERTMGR_PRBS31
#         # Rx Inversion
    RXPATTERN.invert = False
#         # Amplitude Level mV
#         AMPLITUDE = 200
        
#         #user defigned pattern
#         #Tx Pattern
#         #TXPATTERN.pattern = pymlbertmgr.BERTMGR_PATTERNTYPE.BERTMGR_USERDEFINED
#         #USER_DEFIGNED_PATTERN=  pymlbertmgr.UserDefinedPatternDefinition()
#         #USER_DEFIGNED_PATTERN.Pattern1.Pattern=0XAAAAFFFF55550000
#         #USER_DEFIGNED_PATTERN.Pattern1.Repetition=1
#         #USER_DEFIGNED_PATTERN.Pattern2.Pattern=0XFFFF0000FFFF0000
#         #USER_DEFIGNED_PATTERN.Pattern2.Repetition=0
        
#         #Set Linerate
    SUCCESS =  mlbert.mlbertmgr_setLinerate(LINERATE, APPLYCONFIG)
    if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
       raise Exception("Failed to set Linerate! : ", SUCCESS)
    print ("Linerate is set !")
        
#         # set EyeMode
    SUCCESS =  mlbert.mlbertmgr_setEyeMode(EYEMODE, APPLYCONFIG)
    if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
          raise Exception("Failed to set EyeMode! : ", SUCCESS)
    print ("EyeMode is set !")

#         # Enable Gray Coding. Applied for PAM4 Eye Mode.
#         #ENABLE = True
#         #SUCCESS =  mlbert.mlbertmgr_setGrayCoding(ENABLE, APPLYCONFIG)
#         #if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
#         #    raise Exception("Failed to set Gray Coding! : ", SUCCESS)
#         #print ("Gray Coding is set !")
        

#         # Set Taps Mode
    SUCCESS =  mlbert.mlbertmgr_setTapsMode(TAPSMODE, True)
    if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
        raise Exception("Failed to set Taps Mode! : ", SUCCESS)
    print ("Taps Mode is set !")
    APPLYCONFIG = True    # Trigger the configuration of all the applied settings

#         # Set FEC Mode. Check The table of features for compatibility
    SUCCESS =  mlbert.mlbertmgr_setFECMode(FECMODE, FECPATTERN, APPLYCONFIG)
    if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
           raise Exception("Failed to set FEC Mode! : ", SUCCESS)
    print ("FEC Mode is set !")
        
    for channel in range(NB_CHANNELS):
#             #Set Tx Pattern
     SUCCESS =  mlbert.mlbertmgr_setTxPattern(channel, TXPATTERN, APPLYCONFIG) 
     if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
                 raise Exception("Failed to set Tx Pattern! : ", SUCCESS)
     print ("Tx Patternset is set !")

#             #Set Rx Pattern
     SUCCESS =  mlbert.mlbertmgr_setRxPattern(channel, RXPATTERN, APPLYCONFIG) 
     if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
               raise Exception("Failed to set Rx Pattern! : ", SUCCESS)
     print ("Rx Pattern is set !")
# ##################################################################################################################################################
#  # Test Flow 5: Enable – disable Tx, Rx   
    for channel in range(NB_CHANNELS):
#   Edit parameters for your instance
     ISENABLED = ctypes.pointer(ctypes.c_bool(False))
     STATUS = True
#   Enable  Tx
     SUCCESS =  mlbert.mlbertmgr_TxEnable(channel, STATUS)
     if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
      raise Exception("Failed to Enable Tx! :", SUCCESS)
     print ("Tx Enabled !")
            
                
#   Enable  Rx
    SUCCESS =  mlbert.mlbertmgr_RxEnable(channel, STATUS)
    if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
        raise Exception( "Failed to Enable Rx! : ", SUCCESS)
    print ("Rx Enabled !")
               
#   Get Tx Status 
    SUCCESS =  mlbert.mlbertmgr_getTxStatus(channel, ISENABLED)
    if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
       raise Exception("Failed to  Get Tx Status! : ", SUCCESS)
    print ("TX enable status : ", ISENABLED[0])
              
#   Get Rx Status 
    SUCCESS =  mlbert.mlbertmgr_getRxStatus(channel, ISENABLED)
    if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
         raise Exception("Failed to  Get Rx Status! : ", SUCCESS)
    print ("RX enable status : " , ISENABLED[0])
       
# ##################################################################################################################################################
#  # Test Flow 6: Get BERT active configuration settings 

    ADVANCEDAMP = pymlbertmgr.AdvancedAmplitude()
    #         # Main Tap Value (-1000 to +1000)
    ADVANCEDAMP.mainTap = ctypes.c_int(168)
            # Post-emphasis Value (-1000 to +1000)
    ADVANCEDAMP.postEmphasis = ctypes.c_int(0)
            # Pre-emphasis Value (-1000 to +1000)
    ADVANCEDAMP.preEmphasis = ctypes.c_int(0)

    cs = pymlbertmgr.ConfigurationSettings()
    cs.linerate = 10
    cs.SIGMODULATION = pymlbertmgr.BERTMGR_SIGMODULATION.BERTMGR_PAM4
    cs.Tapsmode = pymlbertmgr.BERTMGR_TAPSMODE.BERTMGR_3TAPS
    cs.CLOCKSOURCE = 1
    cs.clockType = 2
    cs.FECMODE = pymlbertmgr.BERTMGR_FECMODE.BERTMGR_FECDISABLED

    for channel in range(NB_CHANNELS):
        cs.txPattern[channel] = pymlbertmgr.BERTMGR_PATTERNTYPE.BERTMGR_PRBS31
        cs.rxPattern[channel] = pymlbertmgr.BERTMGR_PATTERNTYPE.BERTMGR_PRBS31
        cs.rxInvert[channel] = False
        cs.txEnable[channel] = True
        cs.TxPrecoder[channel] = 1
        cs.RxPrecoder[channel] = 1
        cs.ExtendedReach[channel] = 1
        cs.advancedAmplitude[channel] = ADVANCEDAMP
    mlbert.mlbertmgr_setActiveConfig(cs,True)

    cs2 = pymlbertmgr.ConfigurationSettings()
    mlbert.mlbertmgr_GetActiveConfig(ctypes.byref(cs2))

    print ("lineRate of cs2 = ", cs2.linerate)
    print ("SIGMODULATION of cs2 = ", cs2.SIGMODULATION)
    print ("Tapsmode of cs2 = ", cs2.Tapsmode)
    print ("CLOCKSOURCE of cs2 = ", cs2.CLOCKSOURCE)
    print ("clockType of cs2 = ", cs2.clockType)
    print ("FECMODE of cs2 = ", cs2.FECMODE)

    for channel in range(NB_CHANNELS):
        print ("tx pattern of ",channel ," = ", cs2.txPattern[channel])
        print ("rx Pattern of ",channel ," = ", cs2.rxPattern[channel])
        print ("rx Invert of ",channel ," = ", cs2.rxInvert[channel])
        print ("tx Enable of ",channel ," = ", cs2.txEnable[channel])
        print ("tx Precoder of ",channel ," = ", cs2.TxPrecoder[channel])
        print ("rx Precoder of ",channel ," = ", cs2.RxPrecoder[channel])
        print ("rx Extended Reach of ",channel ," = ", cs2.ExtendedReach[channel])

    CONFIG = ctypes.pointer(pymlbertmgr.ConfigurationSettings())
    SUCCESS =  mlbert.mlbertmgr_GetActiveConfig(CONFIG)
    if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
      raise Exception("Failed to get configuration", pymlbertmgr.BERTMGR_STATUS(SUCCESS))
    print("Get Active Configuration Done!")
##################################################################################################################################################
#Test Flow 8: Execute fundamental BER test
        
        # Pre-allocate MEASBERDATA Struct
    MEASBERDATA = (pymlbertmgr.MeasurementsData*1024)()
    DATACOUNT = ctypes.pointer(ctypes.c_int(0))
    # Enable BER Data Accumulation. Otherwise, the latest Data is captured
    ACCUMULATE = True
    # BER Enbaled CHANNELS. First Channel is Enabled
    # If the test is under the fec feachure please check the  mlbertmgr_configureFECLinks for enabling link.
    BERENABLEDCH = 0b00000001
    VALUE = (ctypes.c_ushort*NB_CHANNELS)(0)
    # Before starting the BER accumulation, it is recommended to add a settling time of 2 seconds
    # ML4054B requires 5 seconds after the configuration
    # "pymlbertmgr.getConfigStatus()" will be implemented in a future library release to check the instrument configuration status and avoid adding a sleep time in the application script
    time.sleep(5)  #  For ML4079EN use 10 seconds
    # Initialize Rx Lock Status and Monitor Rx Lock Status
    SUCCESS = pymlbertmgr.BERTMGR_STATUS.BERTMGR_FAILED
    # Call Rx lock Status in a while loop
    RETRY = 20
    # initialize Rx Lock Monitor Flag
    SINGLEMONITORFLAG = pymlbertmgr.BERTMGR_MONITOR_FLAGS.BERTMGR_MONITOR_RXLOCK
            
    SUCCESS =  mlbert.mlbertmgr_enableMonitor(SINGLEMONITORFLAG)
    if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
        raise Exception("Failed to  Enable Monitor! : ", SUCCESS)
    print ("Monitor Flags are Enabled!")
    # Wait for Monitor Data accumulation
    time.sleep(0.35)
    for channel in range(NB_CHANNELS):
        while (VALUE[channel] == 0 and RETRY > 0):
            time.sleep(0.1)    # Sleep for 100 ms
        # Single Read Monitor of Rx Lock Status
            SUCCESS = mlbert.mlbertmgr_singleReadMonitor(SINGLEMONITORFLAG, VALUE)
            if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
                raise Exception("Failed to Read single Monitor! : ", SUCCESS)
            RETRY -=1
        if VALUE[channel] == 1 :
            print("Rx ", channel, " is  locked!")
        else :
            print("Rx ", channel, " is not locked!")


    # Start BER. This function requires Rx Lock.
    mlbert.mlbertmgr_startBER(BERENABLEDCH, ACCUMULATE)
    # BER Counting Time
    # ML4054 BER Accumulation starts 4 seconds after enabling the BER process.
    time.sleep(5) 
           
    # Get Available Data
    SUCCESS =  mlbert.mlbertmgr_getAvailableBERData(MEASBERDATA, DATACOUNT)    
    if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
        raise Exception("Failed to Get Available Data!", SUCCESS)

    # print Out BER Data. Check MeasurementsData struct for more details
    print("Datacount: ", DATACOUNT[0])
    print("Measured BER Data : \r")
    for channel in range(NB_CHANNELS):
        # for ber if the fec is disabled
        print("\nchannel ", channel)
        print("\tEnabled Channels : ", MEASBERDATA[DATACOUNT[0] - 1].berData.enabledChannels[channel])
        print("\tLocked Channels : ", MEASBERDATA[DATACOUNT[0] - 1].berData.lockedChannels[channel])
        print("\tBER Capture Time : ", MEASBERDATA[DATACOUNT[0] - 1].berData.Time[channel])
        print("\tBit Count : ", MEASBERDATA[DATACOUNT[0] - 1].berData.BitCount[channel])     
        print("\tErrorCount_MSB: ", MEASBERDATA[DATACOUNT[0] - 1].berData.ErrorCount_MSB[channel])     
        print("\tErrorCount_LSB: ", MEASBERDATA[DATACOUNT[0] - 1].berData.ErrorCount_LSB[channel])     
        print("\tErrorCount : ", MEASBERDATA[DATACOUNT[0] - 1].berData.ErrorCount[channel])
        print("\tAccumulatedErrorCount_MSB: ", MEASBERDATA[DATACOUNT[0] - 1].berData.AccumulatedErrorCount_MSB[channel])
        print("\tBER_MSB_Interval: ", MEASBERDATA[DATACOUNT[0] - 1].berData.BER_MSB_Interval[channel])
        print("\tBER_MSB_Realtime: ", MEASBERDATA[DATACOUNT[0] - 1].berData.BER_MSB_Realtime[channel])
        print("\tAccumulatedErrorCount_LSB: ", MEASBERDATA[DATACOUNT[0] - 1].berData.AccumulatedErrorCount_LSB[channel])
        print("\tBER_LSB_Interval: ", MEASBERDATA[DATACOUNT[0] - 1].berData.BER_LSB_Interval[channel])
        print("\tBER_LSB_Realtime: ", MEASBERDATA[DATACOUNT[0] - 1].berData.AccumulatedErrorCount_LSB[channel])
        print("\tAccumulatedErrorCount  : ", MEASBERDATA[DATACOUNT[0] - 1].berData.AccumulatedErrorCount[channel])
        print("\tBER_Interval: ", MEASBERDATA[DATACOUNT[0] - 1].berData.BER_Interval[channel])
        print("\tBER Realtime : ", MEASBERDATA[DATACOUNT[0] - 1].berData.BER_Realtime[channel])
    # Stop BER 
    #SUCCESS =  mlbert.mlbertmgr_stopBER()
    #if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
    #    raise Exception("Failed to Stop BER Test!", SUCCESS)
    #print ("BER Test stopped!")
    start_time = time.time()
    csv_filename = "multiLane_BER.csv"
    time_between_samples = 30
    
    try:
        with open(csv_filename, "x", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([
                "Timestamp",
                "Elapsed_s",
                "Channel",
                "BER",
                "Bit_Count",
                "Error_Count"
            ])
    except:
        pass

    print(f"Logging to {csv_filename}")

    while True:

        SUCCESS = mlbert.mlbertmgr_getAvailableBERData(MEASBERDATA, DATACOUNT)

        if SUCCESS != pymlbertmgr.BERTMGR_STATUS.BERTMGR_SUCCESS:
            print("Failed to read BER")
            time.sleep(1)
            continue

        elapsed = time.time() - start_time

        if elapsed >= time_between_samples:
            start_time = time.time()
            with open(csv_filename, "a", newline="") as f:

                writer = csv.writer(f)

                data = MEASBERDATA[0]

                writer.writerow([
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    round(elapsed, 3),
                    0,
                    data.berData.BER_Realtime[0],
                    data.berData.BitCount[0],
                    data.berData.ErrorCount[0]
                ])

            print(
                f"{elapsed:8.1f}s   "
                f"BER={MEASBERDATA[DATACOUNT[0]-1].berData.BER_Realtime[0]:.3e}"
            )

        time.sleep(time_between_samples)

if __name__ == "__main__":
    main()
                   