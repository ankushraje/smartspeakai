import 'package:flutter_test/flutter_test.dart';
import 'package:speaksmart_ai/data/models/models.dart';

void main() {
  test('lesson summary reads stored lesson fields', () {
    final lesson = LessonSummary.fromJson({
      'id': '11111111-1111-1111-1111-111111111111',
      'title': 'Saying hello',
      'summary': 'Practise a greeting.',
      'level': 'beginner',
      'estimated_minutes': 5,
    });
    expect(lesson.title, 'Saying hello');
    expect(lesson.estimatedMinutes, 5);
  });

  test('dashboard keeps an omitted streak honest', () {
    final dashboard = DashboardData.fromJson({
      'greeting_name': 'Asha',
      'english_level': 'beginner',
      'daily_goal_minutes': 10,
      'streak_note': 'Streak tracking is not recorded yet.',
      'continue_lesson': null,
      'subscription': {
        'plan_code': 'free',
        'mock_label': 'Development mock entitlement.',
      },
      'sample_data': true,
      'sample_data_label': 'Phase 1 dashboard.',
    });
    expect(dashboard.greetingName, 'Asha');
    expect(dashboard.continueLesson, isNull);
    expect(dashboard.sampleData, isTrue);
  });
}
