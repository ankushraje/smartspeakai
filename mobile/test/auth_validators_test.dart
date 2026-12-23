import 'package:flutter_test/flutter_test.dart';
import 'package:speaksmart_ai/core/validation/auth_validators.dart';

void main() {
  test('email validator rejects incomplete addresses', () {
    expect(validateEmail(''), isNotNull);
    expect(validateEmail('asha'), isNotNull);
    expect(validateEmail('asha@example.com'), isNull);
  });

  test('password validator requires 8 characters', () {
    expect(validatePassword('short'), isNotNull);
    expect(validatePassword('password1'), isNull);
  });

  test('display name validator requires text', () {
    expect(validateDisplayName('  '), isNotNull);
    expect(validateDisplayName('Asha'), isNull);
  });
}
