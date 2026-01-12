import 'package:cloud_firestore/cloud_firestore.dart';
import '../alert_api.dart';
import 'token_manager.dart';

class SyncManager {
  static const String _syncQueueCollection = 'pending_alerts';

  static Future<void> queueAlertForRetry({
    required String userId,
    required String type,
    required String message,
    required double? latitude,
    required double? longitude,
  }) async {
    try {
      await FirebaseFirestore.instance.collection(_syncQueueCollection).add({
        'userId': userId,
        'type': type,
        'message': message,
        'latitude': latitude,
        'longitude': longitude,
        'timestamp': FieldValue.serverTimestamp(),
        'synced': false,
        'retryCount': 0,
      });
      print('Alert queued for retry');
    } catch (e) {
      print('Failed to queue alert: $e');
    }
  }

  static Future<void> syncPendingAlerts(String username, String password) async {
    try {
      final docs = await FirebaseFirestore.instance
          .collection(_syncQueueCollection)
          .where('synced', isEqualTo: false)
          .limit(10)
          .get();

      for (var doc in docs.docs) {
        try {
          final data = doc.data();
          final retryCount = (data['retryCount'] as int?) ?? 0;

          if (retryCount > 3) {
            print('Max retries exceeded for alert ${doc.id}');
            await doc.reference.update({'synced': false, 'error': 'Max retries exceeded'});
            continue;
          }

          final token = await TokenManager.getValidToken(username, password);
          if (token == null) {
            print('No valid token for sync');
            continue;
          }

          await AlertApi.sendAlertToBackend(
            type: data['type'],
            latitude: data['latitude'],
            longitude: data['longitude'],
            message: data['message'],
          );

          await doc.reference.update({'synced': true});
          print('Synced alert ${doc.id}');
        } catch (e) {
          print('Failed to sync alert: $e');
          await doc.reference.update({
            'retryCount': ((doc.data()['retryCount'] as int?) ?? 0) + 1,
          });
        }
      }
    } catch (e) {
      print('Error in syncPendingAlerts: $e');
    }
  }
}