String? validateEmail(String? value) {
  final email = value?.trim() ?? '';
  if (email.isEmpty || !email.contains('@') || !email.contains('.')) {
    return 'Enter a valid email address.';
  }
  return null;
}

String? validatePassword(String? value) {
  if (value == null || value.length < 8) {
    return 'Use at least 8 characters.';
  }
  return null;
}

String? validateDisplayName(String? value) {
  if (value == null || value.trim().isEmpty) {
    return 'Enter the name you want to use.';
  }
  return null;
}
