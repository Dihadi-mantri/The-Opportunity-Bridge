from app import app, db, User, Campaign
import unittest
from werkzeug.security import generate_password_hash
import os

class AdminWorkflowTest(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test.db'
        app.config['WTF_CSRF_ENABLED'] = False
        self.app = app.test_client()
        with app.app_context():
            db.create_all()
            admin = User(name='Admin', email='admin@test.com', password=generate_password_hash('admin123'), role='admin')
            db.session.add(admin)
            db.session.commit()

    def tearDown(self):
        with app.app_context():
            db.session.remove()
            db.drop_all()
        if os.path.exists('test.db'):
            os.remove('test.db')

    def test_full_flow(self):
        with app.app_context():
            print("\n[1] Signing up Seeker...")
            response = self.app.post('/signup', data={
                'name': 'Test Seeker',
                'email': 'seeker@test.com',
                'password': 'password',
                'role': 'seeker'
            }, follow_redirects=True)
            self.assertEqual(response.status_code, 200)

            print("[2] Logging in Seeker...")
            response = self.app.post('/login', data={'email': 'seeker@test.com', 'password': 'password'}, follow_redirects=True)
            
            print("[3] Creating Campaign...")
            response = self.app.post('/create_campaign', data={
                'title': 'Test Campaign',
                'description': 'Test Desc',
                'goal_amount': '1000',
                'category': 'Education'
            }, follow_redirects=True)
            
            if b'Campaign submitted' not in response.data:
                print("\n!!! FAILURE DUMP !!!")
                print(response.data.decode('utf-8')[:1000])
                print("!!! END DUMP !!!\n")

            self.assertIn(b'Campaign submitted', response.data)
            
            campaign = Campaign.query.filter_by(title='Test Campaign').first()
            self.assertIsNotNone(campaign)
            self.assertEqual(campaign.status, 'pending')
            campaign_id = campaign.id
            print(f"    Campaign Created (ID: {campaign_id}, Status: {campaign.status})")

            self.app.get('/logout')

            print("[4] Logging in Admin...")
            response = self.app.post('/login', data={'email': 'admin@test.com', 'password': 'admin123'}, follow_redirects=True)
            self.assertIn(b'Verification Queue', response.data)
            
            print("[5] Approving Campaign...")
            response = self.app.post(f'/approve_campaign/{campaign_id}', follow_redirects=True)
            self.assertIn(b'Campaign approved successfully', response.data)

            campaign = Campaign.query.get(campaign_id)
            self.assertEqual(campaign.status, 'active')
            print(f"    Campaign Status Updated to: {campaign.status}")
            print("VERIFICATION SUCCESSFUL: Admin Logic & Verification Queue functioning correctly.")

if __name__ == '__main__':
    unittest.main()
