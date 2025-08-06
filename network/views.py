from rest_framework import viewsets, permissions
from django_filters.rest_framework import DjangoFilterBackend
from network.models import NetworkNode
from network.serializers import NetworkNodeSerializer

class IsActiveUser(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_active

class NetworkNodeViewSet(viewsets.ModelViewSet):
    queryset = NetworkNode.objects.all()
    serializer_class = NetworkNodeSerializer
    permission_classes = [IsActiveUser]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['contact__country']

    def perform_update(self, serializer):
        # Запрещаем обновление debt через API
        if 'debt' in serializer.validated_data:
            del serializer.validated_data['debt']
        serializer.save()