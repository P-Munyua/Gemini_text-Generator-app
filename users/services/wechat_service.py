# users/services/wechat_service.py
import requests
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

class WeChatService:
    def __init__(self):
        self.app_id = settings.WECHAT_APP_ID
        self.app_secret = settings.WECHAT_APP_SECRET
        self.redirect_uri = settings.WECHAT_REDIRECT_URI
    
    def get_auth_url(self):
        """Get WeChat authorization URL"""
        base_url = "https://open.weixin.qq.com/connect/qrconnect"
        params = {
            'appid': self.app_id,
            'redirect_uri': self.redirect_uri,
            'response_type': 'code',
            'scope': 'snsapi_login',
            'state': 'wechat_auth'
        }
        return f"{base_url}?{'&'.join([f'{k}={v}' for k, v in params.items()])}#wechat_redirect"
    
    def get_access_token(self, code):
        """Get access token using authorization code"""
        try:
            url = "https://api.weixin.qq.com/sns/oauth2/access_token"
            params = {
                'appid': self.app_id,
                'secret': self.app_secret,
                'code': code,
                'grant_type': 'authorization_code'
            }
            
            response = requests.get(url, params=params)
            data = response.json()
            
            if 'access_token' in data:
                return {
                    'success': True,
                    'access_token': data['access_token'],
                    'openid': data['openid']
                }
            else:
                return {
                    'success': False,
                    'error': data.get('errmsg', 'WeChat authentication failed')
                }
                
        except Exception as e:
            logger.error(f"WeChat token request failed: {e}")
            return {
                'success': False,
                'error': 'WeChat服务暂时不可用'
            }
    
    def get_user_info(self, access_token, openid):
        """Get WeChat user information"""
        try:
            url = "https://api.weixin.qq.com/sns/userinfo"
            params = {
                'access_token': access_token,
                'openid': openid
            }
            
            response = requests.get(url, params=params)
            data = response.json()
            
            if 'openid' in data:
                return {
                    'success': True,
                    'user_info': data
                }
            else:
                return {
                    'success': False,
                    'error': data.get('errmsg', 'Failed to get user info')
                }
                
        except Exception as e:
            logger.error(f"WeChat user info request failed: {e}")
            return {
                'success': False,
                'error': '无法获取用户信息'
            }