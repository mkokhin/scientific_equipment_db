from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import get_user_model
from django.utils import timezone

from users.models import User
from users.serializers import UserSerializer
from equipment.models import Equipment
from equipment.serializers import EquipmentSerializer
from experiments.models import Experiment
from experiments.serializers import ExperimentSerializer
from publications.models import Publication
from publications.serializers import PublicationSerializer


class EquipmentViewSet(viewsets.ModelViewSet):
    queryset = Equipment.objects.all()
    serializer_class = EquipmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=True, methods=['get'])
    def experiments(self, request, pk=None):
        equipment = self.get_object()
        experiments = equipment.experiments.all()
        serializer = ExperimentSerializer(experiments, many=True)
        return Response(serializer.data)


class ExperimentViewSet(viewsets.ModelViewSet):
    serializer_class = ExperimentSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.is_staff or user.has_perm('experiments.can_view_all'):
            return Experiment.objects.all()
        return Experiment.objects.filter(user=user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class PublicationViewSet(viewsets.ModelViewSet):
    queryset = Publication.objects.all()
    serializer_class = PublicationSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    @action(detail=True, methods=['get'])
    def citation(self, request, pk=None):
        publication = self.get_object()
        return Response({'citation': publication.get_citation()})


class UserRegistrationView(APIView):
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response(
                {'message': 'User registered successfully'},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class EquipmentAvailabilityView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request, pk):
        try:
            equipment = Equipment.objects.get(pk=pk)
            
            # Check for upcoming experiments
            upcoming_experiments = equipment.experiments.filter(
                scheduled_date__gte=timezone.now().date(),
                status__in=['draft', 'in_progress']
            ).exists()
            
            availability = {
                'equipment_id': equipment.id,
                'equipment_name': equipment.name,
                'status': equipment.status,
                'is_available': equipment.is_available(),
                'has_upcoming_experiments': upcoming_experiments,
                'next_available_date': None
            }
            
            return Response(availability)
        except Equipment.DoesNotExist:
            return Response(
                {'error': 'Equipment not found'},
                status=status.HTTP_404_NOT_FOUND
            )