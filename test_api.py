#!/usr/bin/env python3
"""
Simple API test script to verify endpoints are working.
Run this after starting the backend server.

Note: Requires 'requests' library. Install with: pip install requests
"""

try:
    import requests
except ImportError:
    print("Error: 'requests' library not found.")
    print("Install it with: pip install requests")
    exit(1)
import time
import os

API_BASE = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("Testing health endpoint...")
    try:
        response = requests.get(f"{API_BASE}/health")
        if response.status_code == 200:
            print("✓ Health check passed")
            return True
        else:
            print(f"✗ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Health check error: {e}")
        return False

def test_upload():
    """Test file upload"""
    print("\nTesting file upload...")
    try:
        # Use sample tabular file
        file_path = "backend/test_data/sample_tabular.csv"
        if not os.path.exists(file_path):
            print(f"✗ Test file not found: {file_path}")
            return None
        
        with open(file_path, 'rb') as f:
            files = {'file': ('sample_tabular.csv', f, 'text/csv')}
            data = {'data_type': 'tabular'}
            response = requests.post(f"{API_BASE}/upload/", files=files, data=data)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✓ Upload successful. File ID: {result['file_id']}")
            return result['file_id']
        else:
            print(f"✗ Upload failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"✗ Upload error: {e}")
        return None

def test_generate(file_id):
    """Test data generation"""
    print("\nTesting data generation (this may take a while)...")
    try:
        payload = {
            "file_id": file_id,
            "num_samples": 50  # Small number for testing
        }
        print("Generating synthetic data...")
        response = requests.post(f"{API_BASE}/generate/tabular", json=payload)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✓ Generation successful. Synthetic File ID: {result['file_id']}")
            return result['file_id']
        else:
            print(f"✗ Generation failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"✗ Generation error: {e}")
        return None

def test_evaluation(file_id, synthetic_file_id):
    """Test evaluation"""
    print("\nTesting evaluation...")
    try:
        params = {
            "file_id": file_id,
            "synthetic_file_id": synthetic_file_id,
            "target_column": "target"
        }
        response = requests.get(f"{API_BASE}/evaluation/metrics", params=params)
        
        if response.status_code == 200:
            result = response.json()
            print("✓ Evaluation successful")
            print(f"  - Accuracy: {result.get('accuracy')}")
            print(f"  - Statistical Similarity: {result.get('statistical_similarity')}")
            print(f"  - Privacy Score: {result.get('privacy_score')}")
            return True
        else:
            print(f"✗ Evaluation failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"✗ Evaluation error: {e}")
        return False

def main():
    print("=" * 60)
    print("API Test Suite")
    print("=" * 60)
    print("\nMake sure the backend server is running on http://localhost:8000")
    print("Press Ctrl+C to cancel, or wait 5 seconds to continue...")
    print()
    
    try:
        time.sleep(5)
    except KeyboardInterrupt:
        print("\nTest cancelled.")
        return
    
    # Test health
    if not test_health():
        print("\n✗ Backend server is not running or not accessible.")
        print("Start the server with: cd backend && uvicorn app.main:app --reload")
        return
    
    # Test upload
    file_id = test_upload()
    if not file_id:
        print("\n✗ Upload test failed. Stopping tests.")
        return
    
    # Test generation (may take time)
    synthetic_file_id = test_generate(file_id)
    if not synthetic_file_id:
        print("\n✗ Generation test failed. Stopping tests.")
        return
    
    # Test evaluation
    test_evaluation(file_id, synthetic_file_id)
    
    print("\n" + "=" * 60)
    print("API tests completed!")
    print("=" * 60)

if __name__ == "__main__":
    main()

