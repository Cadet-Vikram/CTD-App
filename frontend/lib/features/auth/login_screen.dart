import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'auth_provider.dart';

class LoginScreen extends StatefulWidget {
  const LoginScreen({super.key});

  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final _emailController = TextEditingController();
  final _passwordController = TextEditingController();
  
  @override
  Widget build(BuildContext context) {
    final auth = Provider.of<AuthProvider>(context);
    
    return Scaffold(
      appBar: AppBar(title: const Text('Login')),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          children: [
            TextField(
              controller: _emailController,
              decoration: const InputDecoration(labelText: 'Email'),
            ),
            TextField(
              controller: _passwordController,
              decoration: const InputDecoration(labelText: 'Password'),
              obscureText: true,
            ),
            const SizedBox(height: 20),
            auth.isLoading 
              ? const CircularProgressIndicator()
              : ElevatedButton(
                  onPressed: () {
                    auth.login(
                      _emailController.text, 
                      _passwordController.text
                    ).catchError((e) {
                      ScaffoldMessenger.of(context).showSnackBar(
                        SnackBar(content: Text('Error: $e')),
                      );
                    });
                  }, 
                  child: const Text('Login')
                ),
            TextButton(
              onPressed: () {
                // Navigate to Signup
                // For MVP just use login to existing user or create one manually via API
                // Or implement simple Signup dialog
              },
              child: const Text('Create Account'),
            )
          ],
        ),
      ),
    );
  }
}
