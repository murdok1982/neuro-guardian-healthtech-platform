import 'package:flutter_test/flutter_test.dart';
import 'package:neuro_guardian/app.dart';

void main() {
  testWidgets('App renders role selection', (WidgetTester tester) async {
    await tester.pumpWidget(const NeuroGuardianApp());
    expect(find.text('¿Quién eres?'), findsOneWidget);
  });
}
