#!/usr/bin/env python3
"""Install the Material 3 / Android 12 splash screen assets into the generated
Capacitor Android project. The icon itself is copied by the workflow, then this
script writes the colours, legacy background and v31 theme override."""
import re
from pathlib import Path
import sys

res = Path("android/app/src/main/res")
if not res.exists():
    sys.exit("android/app/src/main/res not found")

values = res / "values"
values.mkdir(parents=True, exist_ok=True)

# Brand colours (names are unique so they never clash with Capacitor's theme).
(values / "dd_splash_colors.xml").write_text(
    """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="dd_splash_bg">#0B1220</color>
    <color name="dd_splash_bg2">#16233B</color>
    <color name="dd_splash_accent">#FACC15</color>
</resources>
""",
    encoding="utf-8",
)

# Pre-Android-12 window background: dark gradient + centred crest.
(res / "drawable").mkdir(parents=True, exist_ok=True)
(res / "drawable" / "dd_splash_bg.xml").write_text(
    """<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
    <item>
        <shape android:shape="rectangle">
            <gradient
                android:angle="270"
                android:startColor="@color/dd_splash_bg"
                android:endColor="@color/dd_splash_bg2"
                android:type="linear" />
        </shape>
    </item>
    <item
        android:drawable="@drawable/dd_splash_icon"
        android:gravity="center" />
</layer-list>
""",
    encoding="utf-8",
)

# Android 12+ Material You splash screen.
v31 = res / "values-v31"
v31.mkdir(parents=True, exist_ok=True)
(v31 / "dd_splash_styles.xml").write_text(
    """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="AppTheme.NoActionBarLaunch" parent="Theme.SplashScreen">
        <item name="windowSplashScreenBackground">@color/dd_splash_bg</item>
        <item name="windowSplashScreenAnimatedIcon">@drawable/dd_splash_icon</item>
        <item name="windowSplashScreenIconBackgroundColor">@color/dd_splash_bg</item>
        <item name="postSplashScreenTheme">@style/AppTheme.NoActionBar</item>
        <item name="android:statusBarColor">@color/dd_splash_bg</item>
        <item name="android:navigationBarColor">@color/dd_splash_bg</item>
        <item name="android:windowLightStatusBar">false</item>
    </style>
</resources>
""",
    encoding="utf-8",
)

# Pre-31 launch theme: show the branded layer-list instead of Capacitor's PNG.
styles = values / "styles.xml"
s = styles.read_text(encoding="utf-8")
launch = re.search(
    r'(<style name="AppTheme\.NoActionBarLaunch"[^>]*>)([\s\S]*?)(</style>)', s
)
if not launch:
    sys.exit("AppTheme.NoActionBarLaunch style not found")

body = launch.group(2)
body = re.sub(r'\s*<item name="android:background">[^<]*</item>', "", body)
body = body.rstrip() + """
        <item name="android:background">@drawable/dd_splash_bg</item>
        <item name="android:statusBarColor">@color/dd_splash_bg</item>
        <item name="android:navigationBarColor">@color/dd_splash_bg</item>
    """
s = s[: launch.start()] + launch.group(1) + body + launch.group(3) + s[launch.end():]
styles.write_text(s, encoding="utf-8")

print("Material 3 splash screen patched")
