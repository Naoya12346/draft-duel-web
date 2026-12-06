#!/usr/bin/env python3
"""Add release signing + version info to the generated Capacitor build.gradle."""
from pathlib import Path
import sys

p = Path("android/app/build.gradle")
if not p.exists():
    sys.exit("android/app/build.gradle not found")

s = p.read_text(encoding="utf-8")

if "signingConfigs" not in s:
    s += """
android {
    signingConfigs {
        release {
            storeFile file(System.getenv("ANDROID_KS_PATH"))
            storePassword System.getenv("ANDROID_KS_PASS")
            keyAlias System.getenv("ANDROID_KEY_ALIAS")
            keyPassword System.getenv("ANDROID_KEY_PASS")
            storeType "PKCS12"
        }
    }
    buildTypes {
        release {
            signingConfig signingConfigs.release
            minifyEnabled false
        }
    }
    defaultConfig {
        versionCode project.hasProperty('ddVersionCode') ? ddVersionCode.toInteger() : 1
        versionName project.hasProperty('ddVersionName') ? ddVersionName : "9.1"
    }
}
"""

p.write_text(s, encoding="utf-8")
print("build.gradle patched")
