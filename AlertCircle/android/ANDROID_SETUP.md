# Android client setup

1. Open the `android` folder in Android Studio.
2. Create a Firebase Android app with package `com.alertcircle.app`.
3. Download `google-services.json` into `android/app/` (never commit it).
4. Set `API_BASE_URL` in `app/build.gradle.kts` to your HTTPS backend URL.
5. Sync Gradle and build the APK.
6. Implement authenticated token registration and API session handling before connecting real users.

This scaffold demonstrates the high-importance notification channel and FCM message receiver.
It is not yet a complete Android client for login, SOS creation, location, acknowledgement,
or contact management. The web dashboard and API provide the working initial workflow.
Android notification behavior remains subject to OS version, user settings, device manufacturer,
notification permission and channel settings.
