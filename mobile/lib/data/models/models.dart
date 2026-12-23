class LanguageOption {
  LanguageOption({
    required this.code,
    required this.englishName,
    required this.nativeName,
  });

  final String code;
  final String englishName;
  final String nativeName;

  factory LanguageOption.fromJson(Map<String, dynamic> json) {
    return LanguageOption(
      code: json['code'] as String,
      englishName: json['english_name'] as String,
      nativeName: json['native_name'] as String,
    );
  }
}

class GoalOption {
  GoalOption({required this.code, required this.label});

  final String code;
  final String label;

  factory GoalOption.fromJson(Map<String, dynamic> json) {
    return GoalOption(
      code: json['code'] as String,
      label: json['label'] as String,
    );
  }
}

class UserProfile {
  UserProfile({
    required this.userId,
    required this.email,
    required this.displayName,
    required this.emailVerified,
    required this.onboardingCompleted,
    required this.placementIsEstimate,
    this.nativeLanguageCode,
    this.learningGoal,
    this.englishLevel,
    this.dailyGoalMinutes,
    this.placementStatus,
    this.placementEstimatedLevel,
    this.mockLabel,
  });

  final String userId;
  final String email;
  final String displayName;
  final bool emailVerified;
  final bool onboardingCompleted;
  final bool placementIsEstimate;
  final String? nativeLanguageCode;
  final String? learningGoal;
  final String? englishLevel;
  final int? dailyGoalMinutes;
  final String? placementStatus;
  final String? placementEstimatedLevel;
  final String? mockLabel;

  factory UserProfile.fromJson(Map<String, dynamic> json) {
    return UserProfile(
      userId: json['user_id'] as String,
      email: json['email'] as String,
      displayName: json['display_name'] as String,
      emailVerified: json['email_verified'] as bool,
      onboardingCompleted: json['onboarding_completed'] as bool,
      placementIsEstimate: json['placement_is_estimate'] as bool? ?? true,
      nativeLanguageCode: json['native_language_code'] as String?,
      learningGoal: json['learning_goal'] as String?,
      englishLevel: json['english_level'] as String?,
      dailyGoalMinutes: json['daily_goal_minutes'] as int?,
      placementStatus: json['placement_status'] as String?,
      placementEstimatedLevel: json['placement_estimated_level'] as String?,
      mockLabel: json['mock_label'] as String?,
    );
  }
}

class LessonSummary {
  LessonSummary({
    required this.id,
    required this.title,
    required this.summary,
    required this.level,
    required this.estimatedMinutes,
  });

  final String id;
  final String title;
  final String summary;
  final String level;
  final int estimatedMinutes;

  factory LessonSummary.fromJson(Map<String, dynamic> json) {
    return LessonSummary(
      id: json['id'] as String,
      title: json['title'] as String,
      summary: json['summary'] as String,
      level: json['level'] as String,
      estimatedMinutes: json['estimated_minutes'] as int,
    );
  }
}

class LessonDetail extends LessonSummary {
  LessonDetail({
    required super.id,
    required super.title,
    required super.summary,
    required super.level,
    required super.estimatedMinutes,
    required this.body,
    required this.courseTitle,
    required this.moduleTitle,
  });

  final String body;
  final String courseTitle;
  final String moduleTitle;

  factory LessonDetail.fromJson(Map<String, dynamic> json) {
    return LessonDetail(
      id: json['id'] as String,
      title: json['title'] as String,
      summary: json['summary'] as String,
      level: json['level'] as String,
      estimatedMinutes: json['estimated_minutes'] as int,
      body: json['body'] as String,
      courseTitle: json['course_title'] as String,
      moduleTitle: json['module_title'] as String,
    );
  }
}

class CourseSummary {
  CourseSummary({
    required this.id,
    required this.title,
    required this.description,
    required this.level,
    required this.lessonCount,
  });

  final String id;
  final String title;
  final String description;
  final String level;
  final int lessonCount;

  factory CourseSummary.fromJson(Map<String, dynamic> json) {
    return CourseSummary(
      id: json['id'] as String,
      title: json['title'] as String,
      description: json['description'] as String,
      level: json['level'] as String,
      lessonCount: json['lesson_count'] as int,
    );
  }
}

class PlacementQuestion {
  PlacementQuestion({
    required this.id,
    required this.prompt,
    required this.options,
  });

  final String id;
  final String prompt;
  final List<String> options;

  factory PlacementQuestion.fromJson(Map<String, dynamic> json) {
    return PlacementQuestion(
      id: json['id'] as String,
      prompt: json['prompt'] as String,
      options: (json['options'] as List<dynamic>).cast<String>(),
    );
  }
}

class DashboardData {
  DashboardData({
    required this.greetingName,
    required this.sampleData,
    required this.streakNote,
    required this.subscriptionLabel,
    this.englishLevel,
    this.dailyGoalMinutes,
    this.continueLesson,
    this.sampleDataLabel,
  });

  final String greetingName;
  final String? englishLevel;
  final int? dailyGoalMinutes;
  final String streakNote;
  final LessonSummary? continueLesson;
  final String subscriptionLabel;
  final bool sampleData;
  final String? sampleDataLabel;

  factory DashboardData.fromJson(Map<String, dynamic> json) {
    final lesson = json['continue_lesson'] as Map<String, dynamic>?;
    final subscription = json['subscription'] as Map<String, dynamic>;
    return DashboardData(
      greetingName: json['greeting_name'] as String,
      englishLevel: json['english_level'] as String?,
      dailyGoalMinutes: json['daily_goal_minutes'] as int?,
      streakNote: json['streak_note'] as String,
      continueLesson: lesson == null ? null : LessonSummary.fromJson(lesson),
      subscriptionLabel:
          subscription['mock_label'] as String? ??
          subscription['plan_code'] as String,
      sampleData: json['sample_data'] as bool? ?? false,
      sampleDataLabel: json['sample_data_label'] as String?,
    );
  }
}

class PlanOption {
  PlanOption({
    required this.code,
    required this.name,
    required this.durationLabel,
    required this.illustrativePriceInr,
    required this.pricingNote,
    required this.features,
  });

  final String code;
  final String name;
  final String durationLabel;
  final int illustrativePriceInr;
  final String pricingNote;
  final List<String> features;

  factory PlanOption.fromJson(Map<String, dynamic> json) {
    return PlanOption(
      code: json['code'] as String,
      name: json['name'] as String,
      durationLabel: json['duration_label'] as String,
      illustrativePriceInr: json['illustrative_price_inr'] as int,
      pricingNote: json['pricing_note'] as String,
      features: (json['features'] as List<dynamic>).cast<String>(),
    );
  }
}
