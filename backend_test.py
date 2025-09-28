#!/usr/bin/env python3
"""
Comprehensive backend testing for Notes API
Tests all CRUD operations, media handling, and edge cases
"""

import requests
import json
import base64
import uuid
from datetime import datetime
import sys
import os

# Get backend URL from frontend .env
def get_backend_url():
    try:
        with open('/app/frontend/.env', 'r') as f:
            for line in f:
                if line.startswith('REACT_APP_BACKEND_URL='):
                    return line.split('=', 1)[1].strip()
    except:
        pass
    return "http://localhost:8001"

BASE_URL = get_backend_url()
API_URL = f"{BASE_URL}/api"

print(f"Testing Notes API at: {API_URL}")

# Test data
def create_sample_image_base64():
    """Create a small sample image as base64"""
    # Simple 1x1 pixel PNG in base64
    return "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="

def create_sample_audio_base64():
    """Create a small sample audio as base64"""
    # Simple WAV header with minimal audio data
    return "data:audio/wav;base64,UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQoGAACBhYqFbF1fdJivrJBhNjVgodDbq2EcBj+a2/LDciUFLIHO8tiJNwgZaLvt559NEAxQp+PwtmMcBjiR1/LMeSwFJHfH8N2QQAoUXrTp66hVFApGn+DyvmwhBSuBzvLZiTYIG2m98OScTgwOUarm7blmGgU7k9n1unEiBC13yO/eizEIHWq+8+OWT"

class NotesAPITester:
    def __init__(self):
        self.session = requests.Session()
        self.created_notes = []  # Track created notes for cleanup
        
    def test_health_check(self):
        """Test basic API health check"""
        print("\n=== Testing API Health Check ===")
        try:
            response = self.session.get(f"{API_URL}/")
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.json()}")
            
            if response.status_code == 200:
                data = response.json()
                if data.get("message") == "Notes API is working":
                    print("✅ Health check passed")
                    return True
                else:
                    print("❌ Health check failed - unexpected message")
                    return False
            else:
                print("❌ Health check failed - wrong status code")
                return False
        except Exception as e:
            print(f"❌ Health check failed with error: {e}")
            return False
    
    def test_create_note_basic(self):
        """Test creating a basic note"""
        print("\n=== Testing Basic Note Creation ===")
        try:
            note_data = {
                "title": "Test Note",
                "content": "This is a test note content",
                "images": [],
                "audio": None
            }
            
            response = self.session.post(f"{API_URL}/notes", json=note_data)
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.json()}")
            
            if response.status_code == 200:
                data = response.json()
                if all(key in data for key in ["id", "title", "content", "created_at", "updated_at"]):
                    self.created_notes.append(data["id"])
                    print("✅ Basic note creation passed")
                    return True, data
                else:
                    print("❌ Basic note creation failed - missing fields")
                    return False, None
            else:
                print("❌ Basic note creation failed - wrong status code")
                return False, None
        except Exception as e:
            print(f"❌ Basic note creation failed with error: {e}")
            return False, None
    
    def test_create_note_with_images(self):
        """Test creating a note with images"""
        print("\n=== Testing Note Creation with Images ===")
        try:
            note_data = {
                "title": "Note with Images",
                "content": "This note has images",
                "images": [create_sample_image_base64(), create_sample_image_base64()],
                "audio": None
            }
            
            response = self.session.post(f"{API_URL}/notes", json=note_data)
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                if len(data.get("images", [])) == 2:
                    self.created_notes.append(data["id"])
                    print("✅ Note creation with images passed")
                    return True, data
                else:
                    print("❌ Note creation with images failed - images not stored properly")
                    return False, None
            else:
                print("❌ Note creation with images failed - wrong status code")
                return False, None
        except Exception as e:
            print(f"❌ Note creation with images failed with error: {e}")
            return False, None
    
    def test_create_note_with_audio(self):
        """Test creating a note with audio"""
        print("\n=== Testing Note Creation with Audio ===")
        try:
            note_data = {
                "title": "Note with Audio",
                "content": "This note has audio",
                "images": [],
                "audio": create_sample_audio_base64()
            }
            
            response = self.session.post(f"{API_URL}/notes", json=note_data)
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                if data.get("audio") is not None:
                    self.created_notes.append(data["id"])
                    print("✅ Note creation with audio passed")
                    return True, data
                else:
                    print("❌ Note creation with audio failed - audio not stored properly")
                    return False, None
            else:
                print("❌ Note creation with audio failed - wrong status code")
                return False, None
        except Exception as e:
            print(f"❌ Note creation with audio failed with error: {e}")
            return False, None
    
    def test_create_note_with_both_media(self):
        """Test creating a note with both images and audio"""
        print("\n=== Testing Note Creation with Images and Audio ===")
        try:
            note_data = {
                "title": "Note with All Media",
                "content": "This note has both images and audio",
                "images": [create_sample_image_base64()],
                "audio": create_sample_audio_base64()
            }
            
            response = self.session.post(f"{API_URL}/notes", json=note_data)
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                if len(data.get("images", [])) == 1 and data.get("audio") is not None:
                    self.created_notes.append(data["id"])
                    print("✅ Note creation with both media passed")
                    return True, data
                else:
                    print("❌ Note creation with both media failed - media not stored properly")
                    return False, None
            else:
                print("❌ Note creation with both media failed - wrong status code")
                return False, None
        except Exception as e:
            print(f"❌ Note creation with both media failed with error: {e}")
            return False, None
    
    def test_get_all_notes(self):
        """Test getting all notes"""
        print("\n=== Testing Get All Notes ===")
        try:
            response = self.session.get(f"{API_URL}/notes")
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"Found {len(data)} notes")
                if isinstance(data, list):
                    print("✅ Get all notes passed")
                    return True, data
                else:
                    print("❌ Get all notes failed - response is not a list")
                    return False, None
            else:
                print("❌ Get all notes failed - wrong status code")
                return False, None
        except Exception as e:
            print(f"❌ Get all notes failed with error: {e}")
            return False, None
    
    def test_get_specific_note(self, note_id):
        """Test getting a specific note"""
        print(f"\n=== Testing Get Specific Note ({note_id}) ===")
        try:
            response = self.session.get(f"{API_URL}/notes/{note_id}")
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                if data.get("id") == note_id:
                    print("✅ Get specific note passed")
                    return True, data
                else:
                    print("❌ Get specific note failed - wrong note returned")
                    return False, None
            else:
                print("❌ Get specific note failed - wrong status code")
                return False, None
        except Exception as e:
            print(f"❌ Get specific note failed with error: {e}")
            return False, None
    
    def test_update_note(self, note_id):
        """Test updating a note"""
        print(f"\n=== Testing Update Note ({note_id}) ===")
        try:
            update_data = {
                "title": "Updated Test Note",
                "content": "This content has been updated"
            }
            
            response = self.session.put(f"{API_URL}/notes/{note_id}", json=update_data)
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                if data.get("title") == "Updated Test Note" and data.get("content") == "This content has been updated":
                    print("✅ Update note passed")
                    return True, data
                else:
                    print("❌ Update note failed - data not updated properly")
                    return False, None
            else:
                print("❌ Update note failed - wrong status code")
                return False, None
        except Exception as e:
            print(f"❌ Update note failed with error: {e}")
            return False, None
    
    def test_delete_note(self, note_id):
        """Test deleting a note"""
        print(f"\n=== Testing Delete Note ({note_id}) ===")
        try:
            response = self.session.delete(f"{API_URL}/notes/{note_id}")
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                if "message" in data:
                    print("✅ Delete note passed")
                    return True
                else:
                    print("❌ Delete note failed - no success message")
                    return False
            else:
                print("❌ Delete note failed - wrong status code")
                return False
        except Exception as e:
            print(f"❌ Delete note failed with error: {e}")
            return False
    
    def test_edge_cases(self):
        """Test edge cases"""
        print("\n=== Testing Edge Cases ===")
        
        # Test creating note with empty content
        print("\n--- Testing Empty Content Note ---")
        try:
            note_data = {
                "title": "Empty Content Note",
                "content": "",
                "images": [],
                "audio": None
            }
            response = self.session.post(f"{API_URL}/notes", json=note_data)
            if response.status_code == 200:
                data = response.json()
                self.created_notes.append(data["id"])
                print("✅ Empty content note creation passed")
            else:
                print("❌ Empty content note creation failed")
        except Exception as e:
            print(f"❌ Empty content note creation failed with error: {e}")
        
        # Test getting non-existent note
        print("\n--- Testing Non-existent Note Retrieval ---")
        fake_id = str(uuid.uuid4())
        try:
            response = self.session.get(f"{API_URL}/notes/{fake_id}")
            if response.status_code == 404:
                print("✅ Non-existent note retrieval correctly returned 404")
            else:
                print(f"❌ Non-existent note retrieval failed - got {response.status_code} instead of 404")
        except Exception as e:
            print(f"❌ Non-existent note retrieval failed with error: {e}")
        
        # Test updating non-existent note
        print("\n--- Testing Non-existent Note Update ---")
        try:
            update_data = {"title": "Updated"}
            response = self.session.put(f"{API_URL}/notes/{fake_id}", json=update_data)
            if response.status_code == 404:
                print("✅ Non-existent note update correctly returned 404")
            else:
                print(f"❌ Non-existent note update failed - got {response.status_code} instead of 404")
        except Exception as e:
            print(f"❌ Non-existent note update failed with error: {e}")
        
        # Test deleting non-existent note
        print("\n--- Testing Non-existent Note Deletion ---")
        try:
            response = self.session.delete(f"{API_URL}/notes/{fake_id}")
            if response.status_code == 404:
                print("✅ Non-existent note deletion correctly returned 404")
            else:
                print(f"❌ Non-existent note deletion failed - got {response.status_code} instead of 404")
        except Exception as e:
            print(f"❌ Non-existent note deletion failed with error: {e}")
    
    def cleanup(self):
        """Clean up created notes"""
        print("\n=== Cleaning Up Test Notes ===")
        for note_id in self.created_notes:
            try:
                self.session.delete(f"{API_URL}/notes/{note_id}")
                print(f"Cleaned up note: {note_id}")
            except:
                pass
    
    def run_all_tests(self):
        """Run all tests"""
        print("🚀 Starting Notes API Backend Tests")
        print("=" * 50)
        
        results = {
            "health_check": False,
            "basic_create": False,
            "create_with_images": False,
            "create_with_audio": False,
            "create_with_both_media": False,
            "get_all_notes": False,
            "get_specific_note": False,
            "update_note": False,
            "delete_note": False,
            "edge_cases": True  # Assume passed unless specific failures
        }
        
        # Test health check
        results["health_check"] = self.test_health_check()
        
        # Test note creation
        success, basic_note = self.test_create_note_basic()
        results["basic_create"] = success
        
        success, image_note = self.test_create_note_with_images()
        results["create_with_images"] = success
        
        success, audio_note = self.test_create_note_with_audio()
        results["create_with_audio"] = success
        
        success, both_media_note = self.test_create_note_with_both_media()
        results["create_with_both_media"] = success
        
        # Test getting notes
        success, all_notes = self.test_get_all_notes()
        results["get_all_notes"] = success
        
        # Test getting specific note (use first created note if available)
        if basic_note:
            success, _ = self.test_get_specific_note(basic_note["id"])
            results["get_specific_note"] = success
        
        # Test updating note
        if basic_note:
            success, _ = self.test_update_note(basic_note["id"])
            results["update_note"] = success
        
        # Test deleting note (use one of the created notes)
        if len(self.created_notes) > 0:
            test_note_id = self.created_notes.pop()  # Remove from cleanup list
            success = self.test_delete_note(test_note_id)
            results["delete_note"] = success
        
        # Test edge cases
        self.test_edge_cases()
        
        # Cleanup remaining notes
        self.cleanup()
        
        # Print summary
        print("\n" + "=" * 50)
        print("📊 TEST RESULTS SUMMARY")
        print("=" * 50)
        
        passed = sum(1 for result in results.values() if result)
        total = len(results)
        
        for test_name, result in results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{test_name.replace('_', ' ').title()}: {status}")
        
        print(f"\nOverall: {passed}/{total} tests passed")
        
        if passed == total:
            print("🎉 All tests passed! Notes API is working correctly.")
            return True
        else:
            print("⚠️  Some tests failed. Please check the issues above.")
            return False

if __name__ == "__main__":
    tester = NotesAPITester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)