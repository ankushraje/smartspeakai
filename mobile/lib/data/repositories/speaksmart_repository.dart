import 'package:speaksmart_ai/core/network/api_client.dart';
import 'package:speaksmart_ai/data/models/models.dart';

class SpeakSmartRepository {
  SpeakSmartRepository(this._api);

  final ApiClient _api;

  Future<Map<String, dynamic>> health() async {
    return Map<String, dynamic>.from(await _api.get('/health') as Map);
  }

  Future<String> signup({
    required String email,
    required String password,
    required String displayName,
  }) async {
    final data = await _api.post(
      '/api/v1/auth/signup',
      data: {'email': email, 'password': password, 'display_name': displayName},
    ) as Map;
    return data['access_token'] as String;
  }

  Future<String> login({
    required String email,
    required String password,
  }) async {
    final data = await _api.post(
      '/api/v1/auth/login',
      data: {'email': email, 'password': password},
    ) as Map;
    return data['access_token'] as String;
  }

  Future<String> forgotPassword(String email) async {
    final data = await _api.post(
      '/api/v1/auth/forgot-password',
      data: {'email': email},
    ) as Map;
    return data['mock_label'] as String? ?? data['message'] as String;
  }

  Future<void> logout() async {
    await _api.post('/api/v1/auth/logout');
  }

  Future<UserProfile> me() async {
    return UserProfile.fromJson(
      Map<String, dynamic>.from(await _api.get('/api/v1/users/me') as Map),
    );
  }

  Future<UserProfile> updateProfile(Map<String, dynamic> body) async {
    return UserProfile.fromJson(
      Map<String, dynamic>.from(
        await _api.patch('/api/v1/users/me', data: body) as Map,
      ),
    );
  }

  Future<String> requestDeletion() async {
    final data = await _api.post('/api/v1/users/me/deletion-request') as Map;
    return data['message'] as String;
  }

  Future<List<LanguageOption>> languages() async {
    final data = await _api.get('/api/v1/languages') as List;
    return data
        .map(
          (item) =>
              LanguageOption.fromJson(Map<String, dynamic>.from(item as Map)),
        )
        .toList();
  }

  Future<List<GoalOption>> goals() async {
    final data = await _api.get('/api/v1/learning-goals') as List;
    return data
        .map(
          (item) => GoalOption.fromJson(Map<String, dynamic>.from(item as Map)),
        )
        .toList();
  }

  Future<List<PlacementQuestion>> placementQuestions() async {
    final data = await _api.get('/api/v1/assessment/placement') as List;
    return data
        .map(
          (item) => PlacementQuestion.fromJson(
            Map<String, dynamic>.from(item as Map),
          ),
        )
        .toList();
  }

  Future<Map<String, dynamic>> skipPlacement() async {
    return Map<String, dynamic>.from(
      await _api.post('/api/v1/assessment/placement/skip') as Map,
    );
  }

  Future<Map<String, dynamic>> submitPlacement(Map<String, int> answers) async {
    return Map<String, dynamic>.from(
      await _api.post(
        '/api/v1/assessment/placement/submit',
        data: {'answers': answers},
      ) as Map,
    );
  }

  Future<DashboardData> dashboard() async {
    return DashboardData.fromJson(
      Map<String, dynamic>.from(await _api.get('/api/v1/dashboard') as Map),
    );
  }

  Future<List<CourseSummary>> courses() async {
    final data = await _api.get('/api/v1/courses') as Map;
    final items = data['items'] as List<dynamic>;
    return items
        .map(
          (item) =>
              CourseSummary.fromJson(Map<String, dynamic>.from(item as Map)),
        )
        .toList();
  }

  Future<List<LessonSummary>> lessons() async {
    final data = await _api.get('/api/v1/lessons') as Map;
    final items = data['items'] as List<dynamic>;
    return items
        .map(
          (item) =>
              LessonSummary.fromJson(Map<String, dynamic>.from(item as Map)),
        )
        .toList();
  }

  Future<LessonDetail> lesson(String id) async {
    return LessonDetail.fromJson(
      Map<String, dynamic>.from(await _api.get('/api/v1/lessons/$id') as Map),
    );
  }

  Future<List<PlanOption>> plans() async {
    final data = await _api.get('/api/v1/subscriptions/plans') as List;
    return data
        .map(
          (item) => PlanOption.fromJson(Map<String, dynamic>.from(item as Map)),
        )
        .toList();
  }

  Future<Map<String, dynamic>> mockTranslate(
    String text,
    String? language,
  ) async {
    return Map<String, dynamic>.from(
      await _api.post(
        '/api/v1/ai/translate',
        data: {
          'text': text,
          'mode': 'translate',
          'preferred_language': language,
        },
      ) as Map,
    );
  }
}
