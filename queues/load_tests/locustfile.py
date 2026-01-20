"""
Locust load tests for Queue Management SaaS

Tests:
- Mass queue joins (10k concurrent)
- Concurrent status checks
- Release bursts
- Realistic spike scenarios
"""
from locust import HttpUser, task, between, events
from locust.contrib.fasthttp import FastHttpUser
import random
import json
import logging

logger = logging.getLogger(__name__)


class QueueUser(FastHttpUser):
    """Base user class for queue operations"""
    wait_time = between(0.1, 0.5)  # Wait between 0.1-0.5 seconds
    
    def on_start(self):
        """Setup: Get authentication token"""
        import os
        self.api_key = getattr(self.environment.parsed_options, 'api_key', None) or os.getenv('API_KEY', '')
        self.token = None
        self.queue_id = None
        self.entry_ids = []
        
        if not self.api_key:
            logger.error("API_KEY not provided. Set environment variable or use --api-key")
            return
        
        # Get JWT token
        response = self.client.post(
            "/auth/token",
            params={"api_key": self.api_key},
            name="auth_token"
        )
        
        if response.status_code == 200:
            self.token = response.json()["access_token"]
            self.client.headers = {"Authorization": f"Bearer {self.token}"}
            
            # Create a queue for this user
            queue_response = self.client.post(
                "/queues",
                json={"name": f"load_test_queue_{random.randint(1000, 9999)}"},
                name="create_queue"
            )
            
            if queue_response.status_code == 201:
                self.queue_id = queue_response.json()["id"]
                logger.info(f"User {self.id} created queue {self.queue_id}")
        else:
            logger.error(f"Failed to authenticate: {response.status_code}")
            self.environment.runner.quit()
    
    @task(10)
    def join_queue(self):
        """Join queue - high frequency operation"""
        if not self.queue_id:
            return
        
        response = self.client.post(
            f"/queues/{self.queue_id}/join",
            json={"entry_data": f"load_test_entry_{random.randint(10000, 99999)}"},
            name="join_queue",
            catch_response=True
        )
        
        if response.status_code == 200:
            data = response.json()
            self.entry_ids.append(data["entry_id"])
            response.success()
        else:
            response.failure(f"Join failed: {response.status_code}")
    
    @task(5)
    def check_status(self):
        """Check queue status - medium frequency"""
        if not self.queue_id:
            return
        
        response = self.client.get(
            f"/queues/{self.queue_id}/status",
            name="queue_status",
            catch_response=True
        )
        
        if response.status_code == 200:
            response.success()
        else:
            response.failure(f"Status check failed: {response.status_code}")
    
    @task(3)
    def release_entry(self):
        """Release entry - lower frequency"""
        if not self.queue_id or not self.entry_ids:
            return
        
        # Release a random entry
        entry_id = random.choice(self.entry_ids)
        
        response = self.client.post(
            f"/queues/{self.queue_id}/release",
            json={"entry_id": entry_id},
            name="release_entry",
            catch_response=True
        )
        
        if response.status_code == 200:
            self.entry_ids.remove(entry_id)
            response.success()
        else:
            response.failure(f"Release failed: {response.status_code}")
    
    @task(1)
    def get_metrics(self):
        """Get queue metrics - low frequency"""
        if not self.queue_id:
            return
        
        response = self.client.get(
            f"/queues/{self.queue_id}/metrics",
            name="queue_metrics",
            catch_response=True
        )
        
        if response.status_code == 200:
            response.success()
        else:
            response.failure(f"Metrics failed: {response.status_code}")


class MassJoinUser(FastHttpUser):
    """User class for mass join testing"""
    wait_time = between(0.01, 0.1)  # Very fast joins
    
    def on_start(self):
        """Setup: Get authentication token and shared queue"""
        import os
        self.api_key = getattr(self.environment.parsed_options, 'api_key', None) or os.getenv('API_KEY', '')
        self.token = None
        self.queue_id = getattr(self.environment.parsed_options, 'queue_id', None) or int(os.getenv('QUEUE_ID', '0'))
        
        # Get JWT token
        response = self.client.post(
            "/auth/token",
            params={"api_key": self.api_key},
            name="auth_token"
        )
        
        if response.status_code == 200:
            self.token = response.json()["access_token"]
            self.client.headers = {"Authorization": f"Bearer {self.token}"}
        else:
            logger.error(f"Failed to authenticate: {response.status_code}")
    
    @task
    def join_queue_mass(self):
        """Mass join operation for spike testing"""
        if not self.queue_id:
            return
        
        response = self.client.post(
            f"/queues/{self.queue_id}/join",
            json={"entry_data": f"mass_join_{random.randint(100000, 999999)}"},
            name="mass_join",
            catch_response=True
        )
        
        if response.status_code == 200:
            response.success()
        else:
            response.failure(f"Mass join failed: {response.status_code}")


class StatusCheckUser(FastHttpUser):
    """User class for concurrent status checks"""
    wait_time = between(0.05, 0.2)  # Fast status checks
    
    def on_start(self):
        """Setup: Get authentication token"""
        import os
        self.api_key = getattr(self.environment.parsed_options, 'api_key', None) or os.getenv('API_KEY', '')
        self.token = None
        self.queue_id = getattr(self.environment.parsed_options, 'queue_id', None) or int(os.getenv('QUEUE_ID', '0'))
        
        # Get JWT token
        response = self.client.post(
            "/auth/token",
            params={"api_key": self.api_key},
            name="auth_token"
        )
        
        if response.status_code == 200:
            self.token = response.json()["access_token"]
            self.client.headers = {"Authorization": f"Bearer {self.token}"}
    
    @task
    def concurrent_status_check(self):
        """Concurrent status check operation"""
        if not self.queue_id:
            return
        
        response = self.client.get(
            f"/queues/{self.queue_id}/status",
            name="concurrent_status",
            catch_response=True
        )
        
        if response.status_code == 200:
            response.success()
        else:
            response.failure(f"Status check failed: {response.status_code}")


class ReleaseBurstUser(FastHttpUser):
    """User class for release burst testing"""
    wait_time = between(0.1, 0.3)
    
    def on_start(self):
        """Setup: Get authentication token"""
        import os
        self.api_key = getattr(self.environment.parsed_options, 'api_key', None) or os.getenv('API_KEY', '')
        self.token = None
        self.queue_id = getattr(self.environment.parsed_options, 'queue_id', None) or int(os.getenv('QUEUE_ID', '0'))
        
        # Get JWT token
        response = self.client.post(
            "/auth/token",
            params={"api_key": self.api_key},
            name="auth_token"
        )
        
        if response.status_code == 200:
            self.token = response.json()["access_token"]
            self.client.headers = {"Authorization": f"Bearer {self.token}"}
    
    @task
    def release_burst(self):
        """Release burst operation"""
        if not self.queue_id:
            return
        
        # Get status to find an entry to release
        status_response = self.client.get(f"/queues/{self.queue_id}/status")
        if status_response.status_code == 200:
            status_data = status_response.json()
            if status_data.get("next_entry_id"):
                entry_id = status_data["next_entry_id"]
                
                response = self.client.post(
                    f"/queues/{self.queue_id}/release",
                    json={"entry_id": entry_id},
                    name="release_burst",
                    catch_response=True
                )
                
                if response.status_code == 200:
                    response.success()
                else:
                    response.failure(f"Release burst failed: {response.status_code}")


@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    """Called when the test starts"""
    logger.info("Load test starting...")


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    """Called when the test stops"""
    logger.info("Load test stopping...")


# Custom argument parser - register with Locust
import sys
import os

# Store parsed options in environment
@events.init.add_listener
def on_locust_init(environment, **kwargs):
    """Initialize custom arguments"""
    # Parse custom arguments manually since Locust doesn't support custom args directly
    api_key = None
    queue_id = None
    
    for i, arg in enumerate(sys.argv):
        if arg == "--api-key" and i + 1 < len(sys.argv):
            api_key = sys.argv[i + 1]
        elif arg == "--queue-id" and i + 1 < len(sys.argv):
            try:
                queue_id = int(sys.argv[i + 1])
            except (ValueError, IndexError):
                pass
    
    # Fallback to environment variables
    api_key = api_key or os.getenv('API_KEY', '')
    try:
        queue_id = queue_id or int(os.getenv('QUEUE_ID', '0'))
    except ValueError:
        queue_id = None
    
    if not hasattr(environment, 'parsed_options'):
        class Options:
            pass
        environment.parsed_options = Options()
    environment.parsed_options.api_key = api_key
    environment.parsed_options.queue_id = queue_id

