import 'package:geolocator/geolocator.dart';
import 'package:permission_handler/permission_handler.dart';
import 'package:flutter/foundation.dart';

class PermissionManager {
  /// Request location & notification permissions up-front.
  static Future<void> requestAllPermissions() async {
    try {
      if (kIsWeb) {
        // Web: Geolocator handles its own permission prompt
        return;
      }

      // Request location permission (when-in-use)
      final locStatus = await Permission.locationWhenInUse.request();
      print('Location permission: $locStatus');

      // If permanently denied, open app settings so user can enable
      if (locStatus.isPermanentlyDenied) {
        print('Location permission permanently denied — opening app settings.');
        await openAppSettings();
      }

      // Request notification permission where supported (Android/iOS)
      final notificationStatus = await Permission.notification.status;
      if (notificationStatus.isRestricted || notificationStatus.isDenied || notificationStatus.isLimited) {
        final notifStatus = await Permission.notification.request();
        print('Notification permission: $notifStatus');
        if (notifStatus.isPermanentlyDenied) {
          print('Notification permission permanently denied — opening app settings.');
          await openAppSettings();
        }
      }

      // Ensure location services are enabled at OS level
      final serviceEnabled = await Geolocator.isLocationServiceEnabled();
      if (!serviceEnabled) {
        print('Location services disabled. Opening location settings...');
        await Geolocator.openLocationSettings();
      }
    } catch (e) {
      print('Error requesting permissions: $e');
    }
  }

  /// Safely get current location or null if permissions/services not available.
  static Future<Position?> getLocationSafe() async {
    try {
      if (kIsWeb) {
        // Optionally handle web location differently
        return null;
      }

      // Check permission via permission_handler for more granular states
      final status = await Permission.locationWhenInUse.status;
      if (!status.isGranted) {
        print('Location permission not granted: $status');
        return null;
      }

      final serviceEnabled = await Geolocator.isLocationServiceEnabled();
      if (!serviceEnabled) {
        print('Location services not enabled.');
        return null;
      }

      return await Geolocator.getCurrentPosition(
        desiredAccuracy: LocationAccuracy.high,
        timeLimit: const Duration(seconds: 10),
      );
    } catch (e) {
      print('Error getting location: $e');
      return null;
    }
  }
}