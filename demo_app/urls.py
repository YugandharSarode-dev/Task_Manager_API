from django.urls import re_path,path
from django.conf.urls import include 
from django.conf import settings

from demo_app.model.users import User
from .views.login import LoginViewSet
from .views.forget_password import ForgotPasswordView
from .views.verify_otp import VerifyPasswordView
from .views.reset_password import ResetPasswordView
from .views.logout import LogoutView
from .views.user_impersonate import ImpersonateView
from .views.login_verify_otp import LoginVerifyView
from .views.user import  UserView
from .views.task import TaskView



""" User login/ add/ logout profile urls"""
urlpatterns = [
    re_path(r'^login/$', LoginViewSet.as_view()),
    re_path(r'^logout/$', LogoutView.as_view()),
]

""" User forget_password/ verify_otp/ reset_password/ profile urls"""
urlpatterns += [
    re_path(r'^forget_password/$', ForgotPasswordView.as_view()),
    re_path(r'^verify_otp/$', VerifyPasswordView.as_view()),
    re_path(r'^reset_password/$', ResetPasswordView.as_view()),
]

""" User impersonate"""
urlpatterns += [
    re_path(r'^user-impersonate/(?P<id>.+)/$', ImpersonateView.as_view({'get': 'retrieve'})),
]

""" login-verify-otp"""
urlpatterns += [
    re_path(r'^login-verify-otp/$', LoginVerifyView.as_view({'get': 'retrieve'})),
]

        

from .views.student import StudentView

''' Student '''
urlpatterns += [
    re_path(r'^student/$', StudentView.as_view({'get': 'list', 'post': 'create', 'put': 'partial_update', 'delete': 'bulk_delete'})),
    re_path(r'^student/(?P<id>.+)/$', StudentView.as_view({'get': 'retrieve', 'delete': 'delete'})),
]


from .views.products import ProductsView

''' Products '''
urlpatterns += [
    re_path(r'^products/$', ProductsView.as_view({'get': 'list', 'post': 'create'})),
    re_path(r'^products/(?P<id>.+)/$', ProductsView.as_view({'get': 'retrieve' , 'put': 'partial_update', 'delete': 'bulk_delete', 'delete': 'delete'})),
]
           
  
'''users'''
urlpatterns += [
    path('register/', UserView.as_view({'post': 'create'}), name='register'),
    path('update/', UserView.as_view({'put': 'update'}), name='update'),
    path('me/', UserView.as_view({'get': 'list'}), name='me'),
    path('delete/', UserView.as_view({'delete': 'delete'}), name='delete'),
    path('login/', LoginViewSet.as_view(), name='login')
]

'''tasks'''
urlpatterns += [
    path('listtask/', TaskView.as_view({'get': 'list'}), name='task-list-list'),
    path('registertask/', TaskView.as_view({'post': 'create'}), name='task-list-create'),
    path('updatetask/<int:id>/', TaskView.as_view({'put': 'update'}), name='task-list-update'),
    path('deletetask/<int:id>/', TaskView.as_view({'delete': 'delete'}), name='task-list-delete'),

]

