from ast import mod
from django.db import models
import uuid

# Create your models here.
class ChatSession(models.Model):
    name  = models.CharField(max_length=100)
    session_id = models.CharField(max_length=10)
    created_at = models.DateTimeField(auto_now_add=True)
    live = models.BooleanField(default=True)
    
    @classmethod
    def create(cls, name):
        session_id = str(uuid.uuid4())[:8]
        session = cls.objects.create(name=name, session_id=session_id)
        
        # Create 4 buttons
        Button.objects.create(
            button_number='1',
            color='yellow',
            in_session=session,
            has_screen=False
        )
        Button.objects.create(
            button_number='2',
            color='blue',
            in_session=session,
            has_screen=True
        )
        Button.objects.create(
            button_number='3',
            color='green',
            in_session=session,
            has_screen=True
        )
        Button.objects.create(
            button_number='4',
            color='red',
            in_session=session,
            has_screen=True
        )
        
        return session

class ChatMessage(models.Model):
    chatsession = models.ForeignKey(ChatSession, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    event = models.BooleanField(default=False)  # for special coloring in chat UI

class Button(models.Model):
    # button may be numbered 1 - 4
    button_number = models.CharField(max_length=1)
    color = models.CharField(max_length=10)

    in_session = models.ForeignKey(ChatSession, on_delete=models.CASCADE)
    is_function_bound = models.BooleanField(default=False)

    tool_call_data = models.CharField(max_length=100, blank=True)
    wipe_after_use = models.BooleanField(default=False)

    has_screen = models.BooleanField(default=True)
    led_screen_context = models.CharField(max_length=50, default="Connected")

    last_updated = models.DateTimeField(auto_now=True)
    
    def to_json(self):
        return {
            'id': self.id,
            'button_number': self.button_number,
            'color': self.color,
            'session_id': self.in_session.session_id,
            'is_function_bound': self.is_function_bound,
            'tool_call_data': self.tool_call_data,
            'wipe_after_use': self.wipe_after_use,
            'has_screen': self.has_screen,
            'led_screen_context': self.led_screen_context,
            'last_updated': self.last_updated.isoformat()
        }

    def was_executed(self):
        if self.wipe_after_use:
            self.wipe_after_use = False
            self.led_screen_context = "Connected"
            self.tool_call_data = ""
            self.is_function_bound = False
            self.save()
            return True
        return False


