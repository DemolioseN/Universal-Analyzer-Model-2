"""
Integration test script for Iris Classifier deployment
Trains model, runs FastAPI server, and tests predictions
"""
import subprocess
import time
import requests
import sys
import os
import signal
import socket

def run_test():
    """Run complete deployment test"""
    print("=" * 60)
    print("Iris Classifier Deployment Test")
    print("=" * 60)
    
    # Step 1: Train model
    print("\n[1/3] Training model...")
    try:
        result = subprocess.run(
            [sys.executable, "src/train.py"],
            cwd=".",
            capture_output=True,
            text=True,
            timeout=60
        )
        if result.returncode != 0:
            print(f"✗ Training failed: {result.stderr}")
            return False
        print("✓ Model trained successfully")
        print(result.stdout)
    except Exception as e:
        print(f"✗ Training error: {e}")
        return False
    
    # Step 2: Start FastAPI server on an available local port
    print("\n[2/3] Starting FastAPI server...")
    with socket.socket() as port_socket:
        port_socket.bind(("127.0.0.1", 0))
        server_port = port_socket.getsockname()[1]
    api_url = f"http://127.0.0.1:{server_port}"
    server_process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", str(server_port)],
        cwd=".",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    try:
        # Wait for readiness instead of assuming startup always takes the same time.
        for _ in range(40):
            if server_process.poll() is not None:
                break
            try:
                response = requests.get(f"{api_url}/", timeout=1)
                if response.status_code == 200:
                    break
            except requests.exceptions.RequestException:
                time.sleep(0.25)
        else:
            print("✗ Server did not become ready")
            return False

        if server_process.poll() is not None:
            print("✗ Server exited during startup")
            return False

        # Step 3: Test endpoints
        print("✓ Server started (PID: {})".format(server_process.pid))
        print("\n[3/3] Testing endpoints...")
        
        # Test health check
        response = requests.get(f"{api_url}/", timeout=5)
        if response.status_code != 200:
            print(f"✗ Health check failed: {response.status_code}")
            return False
        print("✓ Health check passed")
        
        # Test metrics
        response = requests.get(f"{api_url}/metrics", timeout=5)
        if response.status_code != 200:
            print(f"✗ Metrics endpoint failed: {response.status_code}")
            return False
        print("✓ Metrics endpoint passed")
        
        # Test prediction (Setosa)
        test_cases = [
            {
                "name": "Setosa",
                "expected": "setosa",
                "features": {"sepal_length": 5.1, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2}
            },
            {
                "name": "Versicolor",
                "expected": "versicolor",
                "features": {"sepal_length": 5.9, "sepal_width": 3.0, "petal_length": 4.2, "petal_width": 1.5}
            },
            {
                "name": "Virginica",
                "expected": "virginica",
                "features": {"sepal_length": 6.3, "sepal_width": 3.3, "petal_length": 6.0, "petal_width": 2.5}
            }
        ]
        
        for test in test_cases:
            response = requests.post(
                f"{api_url}/predict",
                json=test["features"],
                timeout=5
            )
            if response.status_code != 200:
                print(f"✗ Prediction failed for {test['name']}: {response.status_code}")
                return False
            
            result = response.json()
            if result["prediction"] != test["expected"]:
                print(f"✗ Incorrect prediction for {test['name']}: {result['prediction']}")
                return False
            print(f"✓ {test['name']:12} → {result['prediction']:12} (confidence: {result['confidence']:.2%})")

        invalid_response = requests.post(
            f"{api_url}/predict",
            json={"sepal_length": -1, "sepal_width": 3.5, "petal_length": 1.4, "petal_width": 0.2},
            timeout=5,
        )
        if invalid_response.status_code != 422:
            print(f"✗ Invalid measurements were not rejected: {invalid_response.status_code}")
            return False
        print("✓ Invalid measurements rejected")
        
        print("\n" + "=" * 60)
        print("✓ All tests passed! Deployment successful.")
        print("=" * 60)
        return True
        
    except requests.exceptions.ConnectionError:
        print("✗ Failed to connect to server")
        return False
    except Exception as e:
        print(f"✗ Test error: {e}")
        return False
    finally:
        # Stop server
        print("\nShutting down server...")
        server_process.terminate()
        try:
            server_process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            server_process.kill()
        print("✓ Server stopped")

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    success = run_test()
    sys.exit(0 if success else 1)
