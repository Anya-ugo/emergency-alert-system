// This is a basic Flutter widget test.
//
// To perform an interaction with a widget in your test, use the WidgetTester
// utility in the flutter_test package. For example, you can send tap and scroll
// gestures. You can also use WidgetTester to find child widgets in the widget
// tree, read text, and verify that the values of widget properties are correct.

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mobile_app/main.dart';

void main() {
  testWidgets('Counter increments smoke test', (WidgetTester tester) async {
    // Build our app and trigger a frame.
    await tester.pumpWidget(const MyApp());

    // Verify that our counter starts at 0.
    expect(find.text('0'), findsOneWidget);
    expect(find.text('1'), findsNothing);

    // Tap the '+' icon and trigger a frame.
    await tester.tap(find.byIcon(Icons.add));
    await tester.pump();

    // Verify that our counter has incremented.
    expect(find.text('0'), findsNothing);
    expect(find.text('1'), findsOneWidget);
  });

  testWidgets('Home screen shows SOS and quick-phrase tiles', (WidgetTester tester) async {
    await tester.pumpWidget(const MyApp());

    // Check for SOS tile
    expect(find.text('SOS'), findsOneWidget);

    // Check for Pain tile
    expect(find.text('Pain'), findsOneWidget);

    // Check for Bathroom tile
    expect(find.text('Bathroom'), findsOneWidget);

    // Check for Break tile
    expect(find.text('Break'), findsOneWidget);

    // Check for Firebase Connected message
    expect(find.text('Firebase Connected ✅'), findsOneWidget);
  });
}
