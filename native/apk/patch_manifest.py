#!/usr/bin/env python3
"""Patch the generated Capacitor AndroidManifest for the in-app updater."""
from pathlib import Path
import sys

p = Path("android/app/src/main/AndroidManifest.xml")
if not p.exists():
    sys.exit("AndroidManifest.xml not found")

s = p.read_text(encoding="utf-8")

PERM = '    <uses-permission android:name="android.permission.REQUEST_INSTALL_PACKAGES" />\n'
if "REQUEST_INSTALL_PACKAGES" not in s:
    idx = s.find("<application")
    if idx < 0:
        sys.exit("no <application> tag")
    s = s[:idx] + PERM + s[idx:]

PROVIDER = """        <provider
            android:name="androidx.core.content.FileProvider"
            android:authorities="${applicationId}.fileprovider"
            android:exported="false"
            android:grantUriPermissions="true">
            <meta-data
                android:name="android.support.FILE_PROVIDER_PATHS"
                android:resource="@xml/file_paths" />
        </provider>
"""
if "androidx.core.content.FileProvider" not in s:
    idx = s.rfind("</application>")
    if idx < 0:
        sys.exit("no </application> tag")
    s = s[:idx] + PROVIDER + s[idx:]

p.write_text(s, encoding="utf-8")
print("AndroidManifest patched")
