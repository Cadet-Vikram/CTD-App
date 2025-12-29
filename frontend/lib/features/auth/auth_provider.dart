import 'package:flutter/material.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import '../../api/api_client.dart';

class AuthProvider with ChangeNotifier {
  final ApiClient _apiClient = ApiClient();
  final _storage = const FlutterSecureStorage();
  
  bool _isLoading = false;
  bool get isLoading => _isLoading;

  bool _isAuthenticated = false;
  bool get isAuthenticated => _isAuthenticated;

  Future<void> checkAuth() async {
    String? token = await _storage.read(key: 'token');
    if (token != null) {
      _isAuthenticated = true;
      notifyListeners();
    }
  }

  Future<void> login(String email, String password) async {
    _isLoading = true;
    notifyListeners();
    try {
      final response = await _apiClient.post('/auth/login', {
        'username': email, // OAuth2 form requests 'username'
        'password': password,
      });
      
      String token = response['access_token'];
      await _storage.write(key: 'token', value: token);
      _isAuthenticated = true;
      notifyListeners();
    } catch (e) {
      // Handle error
      rethrow;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> signup(String email, String password, String fullName) async {
    _isLoading = true;
    notifyListeners();
    try {
      await _apiClient.post('/auth/signup', {
        'email': email,
        'password': password,
        'full_name': fullName,
        'role': 'public'
      });
      // Auto login or ask user to login
    } catch (e) {
      rethrow;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> logout() async {
    await _storage.delete(key: 'token');
    _isAuthenticated = false;
    notifyListeners();
  }
}
