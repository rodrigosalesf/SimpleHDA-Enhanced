//
//  SHDAALC.cpp
//  SimpleHDA
//
//  Created by laobamac on 2026/12/6.
//  Copyright © 2026 laobamac. All rights reserved.
//
#include "SHDAALC.hpp"
#include "SHDAOptions.hpp"
#include "SHDAStart.hpp"
#include "kern_alc.hpp"
#include <Headers/kern_api.hpp>
#include <Headers/kern_devinfo.hpp>
#include <libkern/c++/OSArray.h>
#include <libkern/c++/OSDictionary.h>
#include <libkern/c++/OSUnserialize.h>

namespace {
OSDictionary *configuration;
uint32_t patchFailures;
constexpr uint32_t payloadKernel = 24;
bool compatible(uint32_t version, uint32_t min, uint32_t max) {
    return (!min || version >= min) && (!max || version <= max);
}
}
namespace shda {
bool initializeALC() {
    if (selectedBackend() != Backend::Native) return true;
    auto object = OSUnserializeXML(alcPinConfiguration);
    configuration = OSDynamicCast(OSDictionary, object);
    if (!configuration || !OSDynamicCast(OSArray, configuration->getObject("HDAConfigDefault"))) {
        if (object) object->release();
        configuration = nullptr;
        return false;
    }
    AlcEnabler::createShared();
    return AlcEnabler::getShared()->init();
}
OSDictionary *alcConfiguration() { return configuration; }
bool prepareExternalALCLayout() {
    if (!externalALC()) return true;
    auto info = DeviceInfo::create();
    if (!info) return false;
    auto analog = info->audioBuiltinAnalog;
    if (analog && !analog->getProperty("no-controller-inject")) {
        normalizeLayoutProperty(analog, "layout-id");
        normalizeLayoutProperty(analog, "alc-layout-id");
        uint32_t layout;
        if (layoutOverride(layout)) {
            analog->setProperty("alc-layout-id", &layout, sizeof(layout));
            recordLayout(analog, layout, "boot-argument");
        } else if (readLayoutProperty(analog, "alc-layout-id", layout)) {
            recordLayout(analog, layout, "alc-layout-id");
        }
        analog->setProperty("SimpleHDABackend", "native");
    }
    if (info->audioBuiltinDigital) info->audioBuiltinDigital->setProperty("SimpleHDABackend", "native");
    for (size_t i = 0; i < info->videoExternal.size(); ++i)
        if (info->videoExternal[i].audio) info->videoExternal[i].audio->setProperty("SimpleHDABackend", "native");
    DeviceInfo::deleter(info);
    return true;
}
bool compatibleALCResource(uint32_t min, uint32_t max) { return compatible(payloadKernel, min, max); }
bool compatibleALCPatch(const KextPatch &patch) {
    const auto id = patch.patch.kext->id;
    const bool payload = !strcmp(id, "com.apple.driver.AppleHDA") ||
        !strcmp(id, "com.apple.driver.AppleHDAController") || !strcmp(id, "com.apple.iokit.IOHDAFamily");
    return compatible(payload ? payloadKernel : static_cast<uint32_t>(getKernelVersion()), patch.minKernel, patch.maxKernel);
}
void applyALCPatch(KernelPatcher &patcher, const KextPatch &patch) {
    patcher.applyLookupPatch(&patch.patch);
    if (patcher.getError() != KernelPatcher::Error::NoError) {
        IOLog("SimpleHDA: ALC patch failed target=%s error=%d length=%lu count=%lu\n", patch.patch.kext->id,
            static_cast<int>(patcher.getError()), patch.patch.size, patch.patch.count);
        auto root = IORegistryEntry::getRegistryRoot();
        if (root) root->setProperty("SimpleHDAALCPatchFailures", ++patchFailures, 32);
    }
}
bool validateALCLayout(IORegistryEntry *entry, const CodecModInfo *info, uint32_t layout, uint32_t codec, uint32_t revision) {
    bool hasLayout = info->layoutNum == 0;
    bool hasPlatform = info->platformNum == 0;
    for (size_t i = 0; i < info->layoutNum; ++i)
        if (info->layouts[i].layout == layout && compatibleALCResource(info->layouts[i].minKernel, info->layouts[i].maxKernel)) hasLayout = true;
    for (size_t i = 0; i < info->platformNum; ++i)
        if (info->platforms[i].layout == layout && compatibleALCResource(info->platforms[i].minKernel, info->platforms[i].maxKernel)) hasPlatform = true;
    if (entry) {
        entry->setProperty("SimpleHDACodecID", codec, 32);
        entry->setProperty("SimpleHDACodecRevision", revision, 32);
        entry->setProperty("SimpleHDALayoutSupported", hasLayout && hasPlatform);
    }
    if (!hasLayout || !hasPlatform) {
        char detail[160];
        snprintf(detail, sizeof(detail), "codec=%08x revision=%08x layout=%u layout-file=%d platform-file=%d", codec, revision, layout, hasLayout, hasPlatform);
        publishState("unsupported-layout", detail);
    }
    return hasLayout && hasPlatform;
}
void recordALCResource(IORegistryEntry *entry, bool layout, uint32_t selected) {
    if (entry) entry->setProperty(layout ? "SimpleHDALayoutApplied" : "SimpleHDAPlatformApplied", selected, 32);
}
bool acerHeadphoneResetRequested() {
    uint32_t layout;
    return layoutOverride(layout) && layout == 58;
}

void refreshAcerHeadphoneJack(IOService *codec, uintptr_t executeVerb, bool waking) {
    if (!codec || !executeVerb || !acerHeadphoneResetRequested()) return;
    auto group = OSDynamicCast(IOService, codec->getParentEntry(gIOServicePlane));
    uint32_t subsystem;
    if (!readLayoutProperty(group, "IOHDACodecFunctionSubsystemID", subsystem) || subsystem != 0x10251616) return;

    auto device = group->getParentEntry(gIOServicePlane);
    while (device && !device->metaCast("IOHDACodecDevice")) device = device->getParentEntry(gIOServicePlane);
    uint32_t codecId, revision;
    if (!readLayoutProperty(device, "IOHDACodecVendorID", codecId) || codecId != 0x10ec0256 ||
        !readLayoutProperty(device, "IOHDACodecRevisionID", revision) || revision != 0x100002) return;
    auto status = OSDynamicCast(OSString, codec->getProperty("SimpleHDAHeadphoneJackStatus"));
    const bool resetJack = waking || !status || !status->isEqualTo("reset-sent");
    if (!device->getProperty("SimpleHDAAcerLayout58Codec"))
        device->setProperty("SimpleHDAAcerLayout58Codec", true);

    using ExecuteVerb = IOReturn (*)(void *, uint16_t, uint16_t, uint16_t, unsigned *, bool);
    const auto run = reinterpret_cast<ExecuteVerb>(executeVerb);
    const auto verb = [run, device](uint16_t node, uint16_t command, uint16_t data, unsigned &response) {
        return run(device, node, command, data, &response, true) == kIOReturnSuccess;
    };
    unsigned sense, originalIndex, before, reset, after, response;
    // The latch may report "unplugged" before initialization even with a plug
    // seated. Record the observation without using it to suppress the reset.
    if (verb(0x21, 0xf09, 0, sense)) codec->setProperty("SimpleHDAHeadphonePinSense", sense, 32);

    constexpr uint16_t processingNode = 0x20;
    // IOHDACodecDevice takes 4-bit verbs unshifted when the payload is 16-bit.
    constexpr uint16_t setIndex = 0x5, getIndex = 0xd;
    constexpr uint16_t writeCoefficient = 0x4, readCoefficient = 0xc;
    constexpr unsigned resetDetect = 0x8000;

    if (!verb(processingNode, getIndex, 0, originalIndex)) return;
    // Select again on every access: coefficient operations can advance the index.
    const auto read = [&](uint16_t index, unsigned &value) {
        return verb(processingNode, setIndex, index, response) &&
               verb(processingNode, readCoefficient, 0, value);
    };
    const auto write = [&](uint16_t index, uint16_t value) {
        return verb(processingNode, setIndex, index, response) &&
               verb(processingNode, writeCoefficient, value, response);
    };

    // ALC256 coefficient 0x36 can mix pin 0x1a into both analog outputs.
    // Bit 14 disables the headphone feed; clearing bit 13 disables the speaker feed.
    constexpr unsigned headphoneLoopbackDisable = 0x4000;
    constexpr unsigned speakerLoopbackEnable = 0x2000;
    unsigned loopback;
    if (read(0x36, loopback)) {
        codec->setProperty("SimpleHDAAnalogLoopbackBefore", loopback, 32);
        const auto updated = (loopback | headphoneLoopbackDisable) & ~speakerLoopbackEnable;
        if (updated != loopback) {
            write(0x36, static_cast<uint16_t>(updated));
        }
        if (read(0x36, loopback)) {
            codec->setProperty("SimpleHDAAnalogLoopbackAfter", loopback, 32);
            const auto outputMask = headphoneLoopbackDisable | speakerLoopbackEnable;
            codec->setProperty("SimpleHDAAnalogLoopbackDisabled",
                               (loopback & outputMask) == headphoneLoopbackDisable);
        }
    }
    if (!resetJack) {
        verb(processingNode, setIndex, static_cast<uint16_t>(originalIndex), response);
        if (verb(0x21, 0xf09, 0, sense))
            codec->setProperty("SimpleHDAHeadphonePinSenseAfter", sense, 32);
        return;
    }
    if (!read(0x46, before)) {
        verb(processingNode, setIndex, static_cast<uint16_t>(originalIndex), response);
        return;
    }
    codec->setProperty("SimpleHDAHeadphoneDetectBefore", before, 32);
    // ALC256 uses the reset pulse in coefficient 0x1b. Preserve every other bit.
    bool pulsed = false;
    if (read(0x1b, reset)) {
        pulsed = write(0x1b, static_cast<uint16_t>(reset | resetDetect));
        const bool cleared = write(0x1b, static_cast<uint16_t>(reset & ~resetDetect));
        pulsed = pulsed && cleared;
    }
    if (read(0x46, after)) {
        codec->setProperty("SimpleHDAHeadphoneDetectAfter", after, 32);
    }
    const bool restoredIndex = verb(processingNode, setIndex, static_cast<uint16_t>(originalIndex), response);
    if (verb(0x21, 0xf09, 0, sense)) codec->setProperty("SimpleHDAHeadphonePinSenseAfter", sense, 32);
    codec->setProperty("SimpleHDAHeadphoneJackStatus", pulsed && restoredIndex ? "reset-sent" : "reset-error");
}

bool belongsToController(IORegistryEntry *entry, IORegistryEntry *controller) {
    if (!controller) return false;
    for (unsigned depth = 0; entry && depth < 64; ++depth, entry = entry->getParentEntry(gIOServicePlane))
        if (entry == controller) return true;
    return false;
}
}
