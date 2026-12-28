##
#  Copyright (c) 2011 - 2022, ARM Limited. All rights reserved.
#  Copyright (c) 2014, Linaro Limited. All rights reserved.
#  Copyright (c) 2015 - 2020, Intel Corporation. All rights reserved.
#  Copyright (c) 2018, Bingxing Wang. All rights reserved.
#  Copyright (c) Microsoft Corporation.
#
#  SPDX-License-Identifier: BSD-2-Clause-Patent
##

################################################################################
#
# Defines Section - statements that will be processed to create a Makefile.
#
################################################################################
[Defines]
  PLATFORM_NAME                  = yupei
  PLATFORM_GUID                  = 6C1D2E4A-9B37-4F58-8A21-3D5E7C9B0F42
  PLATFORM_VERSION               = 0.1
  DSC_SPECIFICATION              = 0x00010005
  OUTPUT_DIRECTORY               = Build/yupeiPkg
  SUPPORTED_ARCHITECTURES        = AARCH64
  BUILD_TARGETS                  = RELEASE|DEBUG
  SKUID_IDENTIFIER               = DEFAULT
  FLASH_DEFINITION               = yupeiPkg/yupei.fdf
  USE_CUSTOM_DISPLAY_DRIVER      = 0

  #
  # 0 = Mu drivers only. The previous stage's display keeps scanning out, so
  #     the boot manager is visible without any vendor hardware driver.
  # 1 = also load the stock vendor hardware drivers (SMEM, clocks, RPMh, UFS,
  #     USB, charger, ...). Their initialization currently blanks the panel.
  #
  YUPEI_VENDOR_HW                = 0
!ifndef YUPEI_BOOT_GUARD
  DEFINE YUPEI_BOOT_GUARD         = 0
!endif

  #
  # BonitoPkg (the SM8735 platform package) does not branch on SOC_TYPE, but
  # QcomPkg.dsc.inc expects the symbol; 0 keeps the generic path.
  #
  SOC_TYPE                       = 0

!include BonitoPkg/BonitoPkg.dsc.inc

!if ($(USE_CUSTOM_DISPLAY_DRIVER) == 1) && ($(YUPEI_VENDOR_HW) == 0)
  !error The stock DisplayDxe chain needs YUPEI_VENDOR_HW = 1
!endif

[PcdsFixedAtBuild]
  #
  # DDR Memory
  #
  gArmTokenSpaceGuid.PcdSystemMemoryBase|0x80000000

  #
  # UEFI Stack
  #
  gArmPlatformTokenSpaceGuid.PcdCPUCoresStackBase|0xA760D000
  gArmPlatformTokenSpaceGuid.PcdCPUCorePrimaryStackSize|0x40000

  #
  # SMBIOS
  #
  gSiliciumPkgTokenSpaceGuid.PcdSmbiosSystemManufacturer|"Xiaomi"
  gSiliciumPkgTokenSpaceGuid.PcdSmbiosSystemModel|"Xiaomi Pad 8"
  gSiliciumPkgTokenSpaceGuid.PcdSmbiosSystemRetailModel|"yupei"
  gSiliciumPkgTokenSpaceGuid.PcdSmbiosSystemRetailSku|"Pad_8_yupei"
  gSiliciumPkgTokenSpaceGuid.PcdSmbiosSystemBoardModel|"Xiaomi Pad 8"

  #
  # Simple Frame Buffer
  #
  # [yupei Linux DTS] 3200x2136, stride 3200*4, x8r8g8b8 at 0xFC800000 (Pad 8 China unit).
  #
  gSiliciumPkgTokenSpaceGuid.PcdFrameBufferWidth|3200
  gSiliciumPkgTokenSpaceGuid.PcdFrameBufferHeight|2136
  gSiliciumPkgTokenSpaceGuid.PcdFrameBufferColorDepth|32
  # Scale 3 gives 56 lines. The log wraps, so the screen always shows the
  # newest lines; the platform debug level is left unchanged.
  gSiliciumPkgTokenSpaceGuid.PcdFrameBufferFontScale|2
  gSiliciumPkgTokenSpaceGuid.PcdFrameBufferDelay|0

!if $(TARGET) == DEBUG
  gAdvLoggerPkgTokenSpaceGuid.PcdAdvancedLoggerPages|32
  gUniXNUPkgTokenSpaceGuid.PcdUniXNUDeviceModel|"yupei"
  gUniXNUPkgTokenSpaceGuid.PcdUniXNUDebugLevel|0x80000000
!endif

  #
  # Platform PEI
  #
  gQcomPkgTokenSpaceGuid.PcdPlatformType|"LA"
!if $(YUPEI_VENDOR_HW) == 0
  # Intermittent stall right after "MMU: enabled" (int-103 photos): PlatformPeim scanned the stock UEFI's leftover FD window and
  # called into its scheduler protocol. Without the stock vendor drivers nothing reads those HOBs.
  gQcomPkgTokenSpaceGuid.PcdBuildXblHobs|FALSE
!endif

[LibraryClasses]
!if $(TARGET) == DEBUG
  AdvancedLoggerLib|AdvLoggerPkg/Library/AdvancedLoggerLib/Dxe/AdvancedLoggerLib.inf
  AdvancedLoggerAccessLib|AdvLoggerPkg/Library/AdvancedLoggerAccessLib/AdvancedLoggerAccessLib.inf
  AdvancedLoggerHdwPortLib|AdvLoggerPkg/Library/AdvancedLoggerHdwPortLibNull/AdvancedLoggerHdwPortLibNull.inf
  AssertLib|AdvLoggerPkg/Library/AssertLib/AssertLib.inf
  QrEncoderLib|MsGraphicsPkg/Library/QrEncoderLib/QrEncoderLib.inf
!endif
  #
  # Memory Libraries
  #
  MemoryMapLib|yupeiPkg/Library/MemoryMapLib/MemoryMapLib.inf
!if $(YUPEI_VENDOR_HW) == 0
!if $(YUPEI_BOOT_GUARD) == 0
  PlatformSecLib|yupeiPkg/Library/PlatformSecLib/PlatformSecLib.inf
!endif
!endif

  #
  # QCOM Libraries
  #
  ConfigurationMapLib|yupeiPkg/Library/ConfigurationMapLib/ConfigurationMapLib.inf

[Components]
!if $(TARGET) == DEBUG
  UniXNUPkg/Driver/AdvancedLogDxe/AdvancedLogDxe.inf
!endif
  #
  # ACPI Tables
  #
  UniXNUPkg/Application/UniXNU/UniXNU.inf {
!if $(TARGET) == DEBUG
    <LibraryClasses>
      DebugLib|AdvLoggerPkg/Library/BaseDebugLibAdvancedLogger/BaseDebugLibAdvancedLogger.inf
!endif
  }
  UniXNUPkg/Driver/UniXNUDxe/UniXNUDxe.inf
  yupeiPkg/Drivers/YupeiDisplayDepexDxe/YupeiDisplayDepexDxe.inf
  yupeiPkg/Drivers/YupeiGopLogDxe/YupeiGopLogDxe.inf
  yupeiPkg/Drivers/YupeiBootMemoryDxe/YupeiBootMemoryDxe.inf {
!if $(TARGET) == DEBUG
    <LibraryClasses>
      DebugLib|AdvLoggerPkg/Library/BaseDebugLibAdvancedLogger/BaseDebugLibAdvancedLogger.inf
!endif
  }
  UniXNUPkg/Driver/UniXNURamDiskDxe/UniXNURamDiskDxe.inf {
!if $(TARGET) == DEBUG
    <LibraryClasses>
      DebugLib|AdvLoggerPkg/Library/BaseDebugLibAdvancedLogger/BaseDebugLibAdvancedLogger.inf
!endif
  }
  # Meizu USB/key drivers removed: they drive PMIC rails through RPMh/SPMI with Meizu values.
  DarwinBootPkg/Driver/DarwinBoot.inf {
    <BuildOptions>
      *_CLANGPDB_AARCH64_CC_FLAGS = -D M2582_DARWIN_TEXT_CONSOLE
!if $(TARGET) == DEBUG
    <LibraryClasses>
      DebugLib|AdvLoggerPkg/Library/BaseDebugLibAdvancedLogger/BaseDebugLibAdvancedLogger.inf
!endif
  }

[LibraryClasses]
  UniXNULib|UniXNUPkg/Library/UniXNULib/UniXNULib.inf
  FdtLib|MdePkg/Library/BaseFdtLib/BaseFdtLib.inf

!if $(TARGET) == DEBUG
[LibraryClasses.common.DXE_CORE]
  DebugLib|AdvLoggerPkg/Library/BaseDebugLibAdvancedLogger/BaseDebugLibAdvancedLogger.inf
  AdvancedLoggerLib|AdvLoggerPkg/Library/AdvancedLoggerLib/DxeCore/AdvancedLoggerLib.inf
!endif
