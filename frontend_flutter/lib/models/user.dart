class User {
  final String id;
  final String email;
  final String fullName;
  final bool isCaregiver;
  final String? phoneNumber;
  final String? caregiverName;
  final String? caregiverPhone;

  User({
    required this.id,
    required this.email,
    required this.fullName,
    required this.isCaregiver,
    this.phoneNumber,
    this.caregiverName,
    this.caregiverPhone,
  });

  factory User.fromJson(Map<String, dynamic> json) {
    return User(
      id: json['id'] as String,
      email: json['email'] as String,
      fullName: json['full_name'] as String,
      isCaregiver: json['is_caregiver'] as bool,
      phoneNumber: json['phone_number'] as String?,
      caregiverName: json['caregiver']?['full_name'] as String?,
      caregiverPhone: json['caregiver']?['phone_number'] as String?,
    );
  }
}
