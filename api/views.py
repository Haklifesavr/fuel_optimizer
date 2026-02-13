from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .services.optimizer import RouteOptimizer
import os

class OptimizeRouteView(APIView):
    # Load optimizer once at startup
    _optimizer = None
    
    @classmethod
    def get_optimizer(cls):
        if cls._optimizer is None:
            json_path = os.path.join(os.path.dirname(__file__), 'data', 'stations_geocoded.json')
            cls._optimizer = RouteOptimizer(json_path)
        return cls._optimizer
    
    def post(self, request):
        start = request.data.get('start')
        end = request.data.get('end')
        
        if not start or not end:
            return Response(
                {'error': 'Both start and end are required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            optimizer = self.get_optimizer()
            result = optimizer.optimize(start, end)
            return Response(result)
        except Exception as e:
            return Response(
                {'error': str(e)}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
