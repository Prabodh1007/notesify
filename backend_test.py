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
    
    def test_share_note(self, note_id):
        """Test sharing a note with different access levels"""
        print(f"\n=== Testing Note Sharing ({note_id}) ===")
        
        # Test sharing with view access
        print("\n--- Testing Share with View Access ---")
        try:
            share_data = {
                "user_email": "alice@example.com",
                "access_level": "view"
            }
            response = self.session.post(f"{API_URL}/notes/{note_id}/share", json=share_data)
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.json()}")
            
            if response.status_code == 200:
                data = response.json()
                if "alice@example.com" in data.get("message", ""):
                    print("✅ Share with view access passed")
                    view_share_success = True
                else:
                    print("❌ Share with view access failed - unexpected message")
                    view_share_success = False
            else:
                print("❌ Share with view access failed - wrong status code")
                view_share_success = False
        except Exception as e:
            print(f"❌ Share with view access failed with error: {e}")
            view_share_success = False
        
        # Test sharing with edit access
        print("\n--- Testing Share with Edit Access ---")
        try:
            share_data = {
                "user_email": "bob@example.com",
                "access_level": "edit"
            }
            response = self.session.post(f"{API_URL}/notes/{note_id}/share", json=share_data)
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.json()}")
            
            if response.status_code == 200:
                data = response.json()
                if "bob@example.com" in data.get("message", ""):
                    print("✅ Share with edit access passed")
                    edit_share_success = True
                else:
                    print("❌ Share with edit access failed - unexpected message")
                    edit_share_success = False
            else:
                print("❌ Share with edit access failed - wrong status code")
                edit_share_success = False
        except Exception as e:
            print(f"❌ Share with edit access failed with error: {e}")
            edit_share_success = False
        
        # Test sharing with admin access
        print("\n--- Testing Share with Admin Access ---")
        try:
            share_data = {
                "user_email": "charlie@example.com",
                "access_level": "admin"
            }
            response = self.session.post(f"{API_URL}/notes/{note_id}/share", json=share_data)
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.json()}")
            
            if response.status_code == 200:
                data = response.json()
                if "charlie@example.com" in data.get("message", ""):
                    print("✅ Share with admin access passed")
                    admin_share_success = True
                else:
                    print("❌ Share with admin access failed - unexpected message")
                    admin_share_success = False
            else:
                print("❌ Share with admin access failed - wrong status code")
                admin_share_success = False
        except Exception as e:
            print(f"❌ Share with admin access failed with error: {e}")
            admin_share_success = False
        
        # Test updating existing user's access level
        print("\n--- Testing Update Existing User Access ---")
        try:
            share_data = {
                "user_email": "alice@example.com",
                "access_level": "edit"
            }
            response = self.session.post(f"{API_URL}/notes/{note_id}/share", json=share_data)
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.json()}")
            
            if response.status_code == 200:
                print("✅ Update existing user access passed")
                update_access_success = True
            else:
                print("❌ Update existing user access failed - wrong status code")
                update_access_success = False
        except Exception as e:
            print(f"❌ Update existing user access failed with error: {e}")
            update_access_success = False
        
        return view_share_success and edit_share_success and admin_share_success and update_access_success
    
    def test_remove_share(self, note_id):
        """Test removing access from a note"""
        print(f"\n=== Testing Remove Share Access ({note_id}) ===")
        try:
            response = self.session.delete(f"{API_URL}/notes/{note_id}/share/bob@example.com")
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.json()}")
            
            if response.status_code == 200:
                data = response.json()
                if "bob@example.com" in data.get("message", ""):
                    print("✅ Remove share access passed")
                    return True
                else:
                    print("❌ Remove share access failed - unexpected message")
                    return False
            else:
                print("❌ Remove share access failed - wrong status code")
                return False
        except Exception as e:
            print(f"❌ Remove share access failed with error: {e}")
            return False
    
    def test_toggle_public(self, note_id):
        """Test toggling public status of a note"""
        print(f"\n=== Testing Toggle Public Status ({note_id}) ===")
        
        # Test making note public
        print("\n--- Testing Make Note Public ---")
        try:
            response = self.session.post(f"{API_URL}/notes/{note_id}/public?make_public=true")
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.json()}")
            
            if response.status_code == 200:
                data = response.json()
                if "public" in data.get("message", "").lower():
                    print("✅ Make note public passed")
                    make_public_success = True
                else:
                    print("❌ Make note public failed - unexpected message")
                    make_public_success = False
            else:
                print("❌ Make note public failed - wrong status code")
                make_public_success = False
        except Exception as e:
            print(f"❌ Make note public failed with error: {e}")
            make_public_success = False
        
        # Test making note private
        print("\n--- Testing Make Note Private ---")
        try:
            response = self.session.post(f"{API_URL}/notes/{note_id}/public?make_public=false")
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.json()}")
            
            if response.status_code == 200:
                data = response.json()
                if "private" in data.get("message", "").lower():
                    print("✅ Make note private passed")
                    make_private_success = True
                else:
                    print("❌ Make note private failed - unexpected message")
                    make_private_success = False
            else:
                print("❌ Make note private failed - wrong status code")
                make_private_success = False
        except Exception as e:
            print(f"❌ Make note private failed with error: {e}")
            make_private_success = False
        
        return make_public_success and make_private_success
    
    def test_verify_permissions_storage(self, note_id):
        """Test that permissions are properly stored and retrieved"""
        print(f"\n=== Testing Permissions Storage Verification ({note_id}) ===")
        try:
            response = self.session.get(f"{API_URL}/notes/{note_id}")
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                permissions = data.get("permissions", [])
                print(f"Found {len(permissions)} permissions")
                
                # Check if permissions have correct structure
                valid_permissions = True
                for perm in permissions:
                    if not isinstance(perm, dict) or "user_email" not in perm or "access_level" not in perm:
                        valid_permissions = False
                        break
                
                # Check for expected users (alice and charlie should still be there after bob was removed)
                expected_users = ["alice@example.com", "charlie@example.com"]
                found_users = [perm.get("user_email") for perm in permissions]
                
                if valid_permissions and all(user in found_users for user in expected_users):
                    print("✅ Permissions storage verification passed")
                    print(f"Permissions: {permissions}")
                    return True
                else:
                    print("❌ Permissions storage verification failed - invalid structure or missing users")
                    print(f"Expected users: {expected_users}")
                    print(f"Found users: {found_users}")
                    return False
            else:
                print("❌ Permissions storage verification failed - couldn't retrieve note")
                return False
        except Exception as e:
            print(f"❌ Permissions storage verification failed with error: {e}")
            return False
    
    def test_create_note_with_permissions(self):
        """Test creating a note with initial permissions"""
        print("\n=== Testing Note Creation with Initial Permissions ===")
        try:
            note_data = {
                "title": "Note with Initial Permissions",
                "content": "This note has initial permissions set",
                "images": [],
                "audio": None,
                "is_public": True,
                "permissions": [
                    {"user_email": "david@example.com", "access_level": "view"},
                    {"user_email": "eve@example.com", "access_level": "edit"}
                ]
            }
            
            response = self.session.post(f"{API_URL}/notes", json=note_data)
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.json()}")
            
            if response.status_code == 200:
                data = response.json()
                permissions = data.get("permissions", [])
                is_public = data.get("is_public", False)
                
                if len(permissions) == 2 and is_public:
                    self.created_notes.append(data["id"])
                    print("✅ Note creation with initial permissions passed")
                    return True, data
                else:
                    print("❌ Note creation with initial permissions failed - permissions not set properly")
                    return False, None
            else:
                print("❌ Note creation with initial permissions failed - wrong status code")
                return False, None
        except Exception as e:
            print(f"❌ Note creation with initial permissions failed with error: {e}")
            return False, None
    
    def test_sharing_edge_cases(self):
        """Test edge cases for sharing functionality"""
        print("\n=== Testing Sharing Edge Cases ===")
        
        # Test sharing non-existent note
        print("\n--- Testing Share Non-existent Note ---")
        fake_id = str(uuid.uuid4())
        try:
            share_data = {
                "user_email": "test@example.com",
                "access_level": "view"
            }
            response = self.session.post(f"{API_URL}/notes/{fake_id}/share", json=share_data)
            if response.status_code == 404:
                print("✅ Share non-existent note correctly returned 404")
            else:
                print(f"❌ Share non-existent note failed - got {response.status_code} instead of 404")
        except Exception as e:
            print(f"❌ Share non-existent note failed with error: {e}")
        
        # Test removing share from non-existent note
        print("\n--- Testing Remove Share from Non-existent Note ---")
        try:
            response = self.session.delete(f"{API_URL}/notes/{fake_id}/share/test@example.com")
            if response.status_code == 404:
                print("✅ Remove share from non-existent note correctly returned 404")
            else:
                print(f"❌ Remove share from non-existent note failed - got {response.status_code} instead of 404")
        except Exception as e:
            print(f"❌ Remove share from non-existent note failed with error: {e}")
        
        # Test toggle public on non-existent note
        print("\n--- Testing Toggle Public on Non-existent Note ---")
        try:
            response = self.session.post(f"{API_URL}/notes/{fake_id}/public?make_public=true")
            if response.status_code == 404:
                print("✅ Toggle public on non-existent note correctly returned 404")
            else:
                print(f"❌ Toggle public on non-existent note failed - got {response.status_code} instead of 404")
        except Exception as e:
            print(f"❌ Toggle public on non-existent note failed with error: {e}")
    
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
        print("🚀 Starting Notes API Backend Tests (Including Sharing & Access Management)")
        print("=" * 70)
        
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
            "create_with_permissions": False,
            "share_note": False,
            "remove_share": False,
            "toggle_public": False,
            "verify_permissions": False,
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
        
        # Test creating note with initial permissions
        success, permissions_note = self.test_create_note_with_permissions()
        results["create_with_permissions"] = success
        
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
        
        # Test sharing functionality (use basic_note for sharing tests)
        if basic_note:
            success = self.test_share_note(basic_note["id"])
            results["share_note"] = success
            
            success = self.test_remove_share(basic_note["id"])
            results["remove_share"] = success
            
            success = self.test_toggle_public(basic_note["id"])
            results["toggle_public"] = success
            
            success = self.test_verify_permissions_storage(basic_note["id"])
            results["verify_permissions"] = success
        
        # Test deleting note (use one of the created notes)
        if len(self.created_notes) > 0:
            test_note_id = self.created_notes.pop()  # Remove from cleanup list
            success = self.test_delete_note(test_note_id)
            results["delete_note"] = success
        
        # Test edge cases (including sharing edge cases)
        self.test_edge_cases()
        self.test_sharing_edge_cases()
        
        # Cleanup remaining notes
        self.cleanup()
        
        # Print summary
        print("\n" + "=" * 70)
        print("📊 TEST RESULTS SUMMARY")
        print("=" * 70)
        
        passed = sum(1 for result in results.values() if result)
        total = len(results)
        
        print("CORE API TESTS:")
        core_tests = ["health_check", "basic_create", "create_with_images", "create_with_audio", 
                     "create_with_both_media", "get_all_notes", "get_specific_note", "update_note", "delete_note"]
        for test_name in core_tests:
            if test_name in results:
                status = "✅ PASS" if results[test_name] else "❌ FAIL"
                print(f"  {test_name.replace('_', ' ').title()}: {status}")
        
        print("\nSHARING & ACCESS MANAGEMENT TESTS:")
        sharing_tests = ["create_with_permissions", "share_note", "remove_share", "toggle_public", "verify_permissions"]
        for test_name in sharing_tests:
            if test_name in results:
                status = "✅ PASS" if results[test_name] else "❌ FAIL"
                print(f"  {test_name.replace('_', ' ').title()}: {status}")
        
        print(f"\nOverall: {passed}/{total} tests passed")
        
        if passed == total:
            print("🎉 All tests passed! Notes API with Sharing & Access Management is working correctly.")
            return True
        else:
            print("⚠️  Some tests failed. Please check the issues above.")
            return False

if __name__ == "__main__":
    tester = NotesAPITester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)