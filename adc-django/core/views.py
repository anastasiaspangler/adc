from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import ChatSession, ChatMessage, Button

@api_view(['GET'])
def api_root(request):
    return Response({'message': 'ADC Django API is running'})

@api_view(['POST'])
def create_session(request):
    name = request.data.get('name', '')
    if not name:
        return Response({'error': 'Name is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    session = ChatSession.create(name)
    
    return Response({
        'id': session.id,
        'name': session.name,
        'session_id': session.session_id,
        'created_at': session.created_at,
        'live': session.live
    }, status=status.HTTP_201_CREATED)

@api_view(['POST'])
def create_message(request):
    session_id = request.data.get('session_id')
    message = request.data.get('message', '')
    
    if not session_id or not message:
        return Response({'error': 'session_id and message are required'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        session = ChatSession.objects.get(session_id=session_id)
    except ChatSession.DoesNotExist:
        return Response({'error': 'Session not found'}, status=status.HTTP_404_NOT_FOUND)
    
    chat_message = ChatMessage.objects.create(chatsession=session, message=message)
    
    return Response({
        'id': chat_message.id,
        'message': chat_message.message,
        'created_at': chat_message.created_at,
        'session_id': session.session_id
    }, status=status.HTTP_201_CREATED)

@api_view(['POST'])
def remap_button(request):
    session_id = request.data.get('session_id')
    button_color = request.data.get('button_color')
    tool_call_data = request.data.get('tool_call_data', '')
    screen_context = request.data.get('screen_context', '')
    wipe_after_use = request.data.get('wipe_after_use', False)
    
    if not session_id or not button_color:
        return Response({'error': 'session_id and button_color are required'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        session = ChatSession.objects.get(session_id=session_id)
    except ChatSession.DoesNotExist:
        return Response({'error': 'Session not found'}, status=status.HTTP_404_NOT_FOUND)
    
    try:
        button = Button.objects.get(in_session=session, color=button_color)
    except Button.DoesNotExist:
        return Response({'error': 'Button not found'}, status=status.HTTP_404_NOT_FOUND)
    
    button.tool_call_data = tool_call_data
    button.led_screen_context = screen_context
    button.wipe_after_use = wipe_after_use
    button.is_function_bound = True
    button.save()
    
    return Response(button.to_json(), status=status.HTTP_200_OK)

@api_view(['POST'])
def execute_button(request):
    session_id = request.data.get('session_id')
    button_color = request.data.get('button_color')
    
    if not session_id or not button_color:
        return Response({'error': 'session_id and button_color are required'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        session = ChatSession.objects.get(session_id=session_id)
    except ChatSession.DoesNotExist:
        return Response({'error': 'Session not found'}, status=status.HTTP_404_NOT_FOUND)
    
    try:
        button = Button.objects.get(in_session=session, color=button_color)
    except Button.DoesNotExist:
        return Response({'error': 'Button not found'}, status=status.HTTP_404_NOT_FOUND)
    
    was_executed = button.was_executed()
    
    return Response({
        'was_executed': was_executed,
        'button': button.to_json()
    }, status=status.HTTP_200_OK)

@api_view(['GET'])
def get_button(request):
    session_id = request.GET.get('session_id')
    button_color = request.GET.get('button_color')
    
    if not session_id or not button_color:
        return Response({'error': 'session_id and button_color are required'}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        session = ChatSession.objects.get(session_id=session_id)
    except ChatSession.DoesNotExist:
        return Response({'error': 'Session not found'}, status=status.HTTP_404_NOT_FOUND)
    
    try:
        button = Button.objects.get(in_session=session, color=button_color)
    except Button.DoesNotExist:
        return Response({'error': 'Button not found'}, status=status.HTTP_404_NOT_FOUND)
    
    return Response(button.to_json(), status=status.HTTP_200_OK)
