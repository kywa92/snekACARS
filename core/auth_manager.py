"""
Authentication manager for login and session management.
"""
import requests
from bs4 import BeautifulSoup
from typing import Optional, Dict
import config


class AuthManager:
    """
    Handles user authentication and session management.
    """

    def __init__(self):
        self.session = requests.Session()
        self.user_data: Optional[Dict] = None
        self.is_authenticated = False

    def login(self, username: str, password: str) -> tuple[bool, Optional[Dict], Optional[str]]:
        """
        Authenticate user via form POST to leapdyn.com.

        Args:
            username: User's username
            password: User's password

        Returns:
            Tuple of (success, user_data, error_message)
        """
        try:
            # Prepare form data
            form_data = {
                'username': username,
                'password': password,
            }

            # POST to login endpoint
            response = self.session.post(
                config.LOGIN_URL,
                data=form_data,
                timeout=config.NETWORK_TIMEOUT,
                allow_redirects=True
            )

            # Check response status
            if response.status_code != 200:
                return False, None, f"Server returned status code {response.status_code}"

            # Parse HTML response
            soup = BeautifulSoup(response.text, 'lxml')

            # Check for error messages in response
            error_div = soup.find('div', class_='error') or soup.find('div', class_='alert-danger')
            if error_div:
                error_text = error_div.get_text(strip=True)
                return False, None, error_text

            # Look for success indicators - this depends on actual server response
            # Common patterns: user data in hidden fields, JSON in script tag, or specific elements

            # Try to extract user data from common patterns
            user_data = self._extract_user_data(soup, response.text)

            if user_data:
                self.user_data = user_data
                self.is_authenticated = True
                return True, user_data, None
            else:
                # Check if login was successful but we just can't parse user data
                # Look for logout link or user profile elements
                if soup.find('a', href=lambda x: x and 'logout' in x.lower()):
                    # Logged in successfully but couldn't extract data
                    self.user_data = {'username': username}
                    self.is_authenticated = True
                    return True, self.user_data, None
                else:
                    return False, None, "Invalid username or password"

        except requests.exceptions.Timeout:
            return False, None, "Connection timeout - please check your internet connection"
        except requests.exceptions.ConnectionError:
            return False, None, "Could not connect to server - please check your internet connection"
        except Exception as e:
            return False, None, f"Login failed: {str(e)}"

    def _extract_user_data(self, soup: BeautifulSoup, html: str) -> Optional[Dict]:
        """
        Extract user data from HTML response.

        Args:
            soup: BeautifulSoup parsed HTML
            html: Raw HTML string

        Returns:
            Dictionary with user data or None
        """
        user_data = {}

        # Pattern 1: Look for hidden input fields with user data
        for hidden_input in soup.find_all('input', type='hidden'):
            name = hidden_input.get('name', '')
            value = hidden_input.get('value', '')
            if name in ['user_id', 'pilot_id', 'username', 'email']:
                user_data[name] = value

        # Pattern 2: Look for meta tags with user data
        for meta in soup.find_all('meta'):
            name = meta.get('name', '')
            content = meta.get('content', '')
            if 'user' in name.lower() or 'pilot' in name.lower():
                user_data[name] = content

        # Pattern 3: Look for data attributes
        user_container = soup.find(attrs={'data-user-id': True})
        if user_container:
            for attr, value in user_container.attrs.items():
                if attr.startswith('data-user-') or attr.startswith('data-pilot-'):
                    key = attr.replace('data-', '')
                    user_data[key] = value

        # Pattern 4: Look for JSON data in script tags
        for script in soup.find_all('script'):
            script_text = script.string
            if script_text and ('user' in script_text.lower() or 'pilot' in script_text.lower()):
                # Try to extract JSON objects (simplified approach)
                import re
                json_match = re.search(r'var\s+user\s*=\s*({[^;]+})', script_text)
                if json_match:
                    try:
                        import json
                        user_obj = json.loads(json_match.group(1))
                        user_data.update(user_obj)
                    except:
                        pass

        return user_data if user_data else None

    def logout(self):
        """
        Clear authentication session.
        """
        self.session.close()
        self.session = requests.Session()
        self.user_data = None
        self.is_authenticated = False

    def get_session(self) -> requests.Session:
        """
        Get the authenticated session for making requests.
        """
        return self.session
