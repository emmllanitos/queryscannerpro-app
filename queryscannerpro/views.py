from rest_framework import viewsets
from .serializers import QueryScannerProSerializer
from .models import QueryFile
import logging

from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from queryscannerpro.getFindQuery import extQuery

logger = logging.getLogger(__name__)


class QueryFileView(viewsets.ModelViewSet):
    serializer_class = QueryScannerProSerializer
    queryset = QueryFile.objects.all()


def validar_campos(filename, content, user):
    if not filename.strip() or not user.strip() or not content.strip():
        return False
    return True


@extend_schema(
    summary='Procesar un archivo SQL',
    description='Extrae las tablas usadas en cada SELECT del contenido y guarda el resultado.',
    request={'multipart/form-data': inline_serializer('ProcesarArchivo', {
        'filename': serializers.CharField(),
        'content': serializers.CharField(),
        'user': serializers.CharField(),
    })},
    responses={200: inline_serializer('ProcesarArchivoRespuesta', {
        'status': serializers.CharField(),
        'query_id': serializers.IntegerField(),
    })},
)
@api_view(['POST'])
@permission_classes([AllowAny])
def procesar_archivo(request):
    if request.method == 'POST':

        try:
            filename = request.POST.get('filename', '')
            content = request.POST.get('content', '')
            user = request.POST.get('user', '')

            if not validar_campos(filename, content, user):
                return Response({'status': 'Error: Los campos no pueden estar vacíos'}, status=400)

            # lógica
            response = extQuery(content)

            # insertar en la base de datos
            query_file = QueryFile(
                filename=filename, result=response, user=user)
            query_file.save()

            # obtener el id del objeto recién insertado
            query_id = query_file.id

            return Response({'status': "success", 'query_id': query_id})

        except Exception:
            # El detalle del error queda en el log del servidor, no se expone al cliente
            logger.exception('Error procesando el archivo %s', filename)
            return Response({'status': "failed", 'error': 'Error interno procesando el archivo'}, status=500)

    return Response({'status': 'Método no permitido'}, status=405)
