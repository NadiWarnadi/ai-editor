import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    response = requests.get(f"{BASE_URL}/api/health")
    print(f"Health Check: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    return response.status_code == 200

def test_upload():
    """Test file upload"""
    # Create a test image
    from PIL import Image
    import io
    
    # Create a simple test image
    img = Image.new('RGB', (100, 100), color='red')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='JPEG')
    img_bytes.seek(0)
    
    files = {'file': ('test.jpg', img_bytes, 'image/jpeg')}
    response = requests.post(f"{BASE_URL}/api/v1/upload", files=files)
    
    print(f"Upload Test: {response.status_code}")
    if response.status_code == 200:
        print(json.dumps(response.json(), indent=2))
        return response.json()['task_id']
    return None

def test_process(task_id):
    """Test processing"""
    data = {
        'operation': 'remove_background',
        'parameters': json.dumps({})
    }
    response = requests.post(f"{BASE_URL}/api/v1/process/{task_id}", data=data)
    print(f"Process Test: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

if __name__ == "__main__":
    print("Testing AI Editor API...")
    print("=" * 50)
    
    # Test 1: Health check
    if test_health():
        print("✓ Health check passed")
    else:
        print("✗ Health check failed")
    
    # Test 2: Upload
    task_id = test_upload()
    if task_id:
        print("✓ Upload test passed")
        
        # Test 3: Process (if upload succeeded)
        test_process(task_id)
    else:
        print("✗ Upload test failed")
    
    print("=" * 50)
    print("Testing complete!")