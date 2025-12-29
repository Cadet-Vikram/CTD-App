import 'dart:io';
import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'package:geolocator/geolocator.dart';
import '../../api/api_client.dart';

class ReportScreen extends StatefulWidget {
  final bool isSighting;
  const ReportScreen({super.key, required this.isSighting});

  @override
  State<ReportScreen> createState() => _ReportScreenState();
}

class _ReportScreenState extends State<ReportScreen> {
  File? _image;
  final _picker = ImagePicker();
  final _formKey = GlobalKey<FormState>();
  final _apiClient = ApiClient();
  
  String? _childName;
  String? _description;
  Position? _currentPosition;
  bool _isLoading = false;

  @override
  void initState() {
    super.initState();
    _determinePosition();
  }

  Future<void> _determinePosition() async {
    bool serviceEnabled;
    LocationPermission permission;

    serviceEnabled = await Geolocator.isLocationServiceEnabled();
    if (!serviceEnabled) {
      return;
    }

    permission = await Geolocator.checkPermission();
    if (permission == LocationPermission.denied) {
      permission = await Geolocator.requestPermission();
      if (permission == LocationPermission.denied) {
        return;
      }
    }

    if (permission == LocationPermission.deniedForever) {
      return;
    }

    _currentPosition = await Geolocator.getCurrentPosition();
    setState(() {});
  }

  Future<void> _getImage(ImageSource source) async {
    final pickedFile = await _picker.pickImage(source: source);

    setState(() {
      if (pickedFile != null) {
        _image = File(pickedFile.path);
      }
    });
  }

  Future<void> _submitReport() async {
    if (!_formKey.currentState!.validate() || _image == null || _currentPosition == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Please provide image and location')),
      );
      return;
    }
    _formKey.currentState!.save();

    setState(() => _isLoading = true);

    try {
      await _apiClient.uploadReport(
        '/reports/',
        _image!,
        {
          'child_name': _childName ?? '',
          'description': _description ?? '',
          'location_lat': _currentPosition!.latitude.toString(),
          'location_long': _currentPosition!.longitude.toString(),
          'status': 'open'
        }
      );
      
      if (!mounted) return;
      Navigator.pop(context);
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Report submitted successfully')),
      );
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error: $e')),
      );
    } finally {
      setState(() => _isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(widget.isSighting ? 'Report Sighting' : 'Report Missing')),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16.0),
        child: Form(
          key: _formKey,
          child: Column(
            children: [
              GestureDetector(
                onTap: () {
                  showModalBottomSheet(context: context, builder: (_) {
                    return Wrap(children: [
                      ListTile(
                        leading: const Icon(Icons.camera_alt),
                        title: const Text('Camera'),
                        onTap: () { _getImage(ImageSource.camera); Navigator.pop(context); }
                      ),
                      ListTile(
                        leading: const Icon(Icons.photo),
                        title: const Text('Gallery'),
                        onTap: () { _getImage(ImageSource.gallery); Navigator.pop(context); }
                      ),
                    ]);
                  });
                },
                child: Container(
                  height: 200,
                  width: double.infinity,
                  color: Colors.grey[200],
                  child: _image != null 
                    ? Image.file(_image!, fit: BoxFit.cover)
                    : const Icon(Icons.add_a_photo, size: 50, color: Colors.grey),
                ),
              ),
              const SizedBox(height: 20),
              if (_currentPosition == null)
                const Text('Fetching Location...', style: TextStyle(color: Colors.red))
              else
                Text('Location: ${_currentPosition!.latitude.toStringAsFixed(4)}, ${_currentPosition!.longitude.toStringAsFixed(4)}'),
              
              const SizedBox(height: 20),
              
              if (!widget.isSighting) 
                TextFormField(
                  decoration: const InputDecoration(labelText: 'Child Name'),
                  onSaved: (val) => _childName = val,
                  validator: (val) => val != null && val.isEmpty ? 'Required' : null,
                ),
                
              TextFormField(
                decoration: const InputDecoration(labelText: 'Description (Age, Gender, Clothes)'),
                maxLines: 3,
                onSaved: (val) => _description = val,
              ),
              
              const SizedBox(height: 20),
              
              _isLoading 
                ? const CircularProgressIndicator()
                : SizedBox(
                    width: double.infinity,
                    child: ElevatedButton(
                      onPressed: _submitReport,
                      child: const Text('Submit Report'),
                    ),
                  )
            ],
          ),
        ),
      ),
    );
  }
}
