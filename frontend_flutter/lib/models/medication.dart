class Medication {
  final String id;
  final String name;
  final String dosage;
  final String scheduleTime;
  final bool isActive;
  final bool isConfirmed;
  final bool isDue;

  Medication({
    required this.id,
    required this.name,
    required this.dosage,
    required this.scheduleTime,
    this.isActive = true,
    this.isConfirmed = false,
    this.isDue = false,
  });

  factory Medication.fromJson(Map<String, dynamic> json) {
    return Medication(
      id: json['id'] as String,
      name: json['name'] as String,
      dosage: json['dosage'] as String,
      scheduleTime: json['schedule_time'] as String,
      isActive: json['is_active'] as bool? ?? true,
      isConfirmed: json['is_confirmed'] as bool? ?? false,
      isDue: json['is_due'] as bool? ?? false,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'name': name,
      'dosage': dosage,
      'schedule_time': scheduleTime,
      'is_active': isActive,
      'is_confirmed': isConfirmed,
      'is_due': isDue,
    };
  }
}
