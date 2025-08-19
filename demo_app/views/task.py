from django.db import transaction
from django.db.models import Q
from oauth2_provider.contrib.rest_framework import OAuth2Authentication
from rest_framework.permissions import IsAuthenticated

''' utility '''
from utility.response import ApiResponse
from utility.utils import MultipleFieldPKModelMixin, CreateRetrieveUpdateViewSet, get_pagination_resp, get_serielizer_error

''' model imports '''
from demo_app.model.task import Task  

''' serializers '''
from demo_app.serializers.task_serializer import TaskSerializer


class TaskView(MultipleFieldPKModelMixin, CreateRetrieveUpdateViewSet, ApiResponse):
    serializer_class = TaskSerializer
    singular_name = 'Task'
    model_class = Task.objects
    permission_classes = [IsAuthenticated]
    authentication_classes = [OAuth2Authentication]

    search_fields = ['id', 'title', 'description', 'status']

    def get_object(self):
        try:
            pk = self.kwargs.get('id')
            return self.model_class.filter(pk=pk, user=self.request.user).first()
        except:
            return None

    def retrieve(self, request, *args, **kwargs):
        """Get single Task by ID"""
        try:
            instance = self.get_object()
            if instance:
                resp_dict = self.transform_single(instance)
                return ApiResponse.response_ok(self, data=resp_dict)

            return ApiResponse.response_not_found(self, message=self.singular_name + ' not found')
        except Exception as e:
            return ApiResponse.response_internal_server_error(self, message=[str(e)])

    @transaction.atomic()
    def create(self, request, *args, **kwargs):
        """Create a new Task (belongs to the user who is logged in)"""
        sp1 = transaction.savepoint()
        try:
            req_data = request.data.copy()
            req_data['user'] = request.user.id   

            serializer = self.serializer_class(data=req_data)
            if serializer.is_valid():
                serializer.save()
                transaction.savepoint_commit(sp1)
                return ApiResponse.response_created(self, data=serializer.data, message=self.singular_name + ' created successfully.')

            error_resp = get_serielizer_error(serializer)
            transaction.savepoint_rollback(sp1)
            return ApiResponse.response_bad_request(self, message=error_resp)

        except Exception as e:
            transaction.savepoint_rollback(sp1)
            return ApiResponse.response_internal_server_error(self, message=[str(e)])

    @transaction.atomic()
    def update(self, request, *args, **kwargs):
        """Update Task if it belongs to logged-in user"""
        sp1 = transaction.savepoint()
        try:
            instance = self.get_object()
            if not instance:
                return ApiResponse.response_not_found(self, message=self.singular_name + ' not found')

            serializer = self.serializer_class(instance, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                transaction.savepoint_commit(sp1)
                return ApiResponse.response_ok(
                    self,
                    data=serializer.data,
                    message=self.singular_name + ' updated successfully.'
                )

            error_resp = get_serielizer_error(serializer)
            transaction.savepoint_rollback(sp1)
            return ApiResponse.response_bad_request(self, message=error_resp)

        except Exception as e:
            transaction.savepoint_rollback(sp1)
            return ApiResponse.response_internal_server_error(self, message=[str(e)])

    def list(self, request, *args, **kwargs):
        """List all tasks of logged-in user with pagination"""
        try:
            query_params = request.query_params
            queryset = self.model_class.filter(user=request.user)

            # Sorting
            sort_by = query_params.get('sort_by') or 'id'
            if query_params.get('sort_direction') == 'descending':
                sort_by = '-' + sort_by
            queryset = queryset.order_by(sort_by)

            # Filtering
            filter_fields = ['status', 'title']
            filter_dict = {field: query_params.get(field) for field in filter_fields if query_params.get(field)}
            if filter_dict:
                queryset = queryset.filter(**filter_dict)

            # Keyword search
            keyword = query_params.get('keyword')
            if keyword:
                queryset = queryset.filter(
                    Q(title__icontains=keyword) |
                    Q(description__icontains=keyword)
                )

            # Transform queryset to list of dicts first
            response_data = [self.transform_single(obj) for obj in queryset]

            # Then apply pagination
            paginated_data = get_pagination_resp(response_data, request)

            return ApiResponse.response_ok(self, data=paginated_data)

        except Exception as e:
            return ApiResponse.response_internal_server_error(self, message=[str(e)])






    def delete(self, request, *args, **kwargs):
        """Delete Task if it belongs to logged-in user"""
        try:
            instance = self.get_object()
            if not instance:
                return ApiResponse.response_not_found(self, message=self.singular_name + ' not found')

            instance.delete()
            return ApiResponse.response_ok(self, message=self.singular_name + ' deleted')

        except Exception as e:
            return ApiResponse.response_internal_server_error(self, message=[str(e)])

    def transform_single(self, instance):
        """Transform single task record into response dict"""
        resp_dict = dict()
        resp_dict['id'] = instance.id
        resp_dict['title'] = instance.title
        resp_dict['description'] = instance.description
        resp_dict['status'] = instance.status
        resp_dict['created_at'] = instance.created_at
        resp_dict['updated_at'] = instance.updated_at
        return resp_dict
