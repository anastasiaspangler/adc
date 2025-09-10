import uuid

from django.db import models

# Create your models here.
class ChatSession(models.Model):
    name  = models.CharField(max_length=100)
    session_id = models.CharField(max_length=10)
    created_at = models.DateTimeField(auto_now_add=True)
    live = models.BooleanField(default=True)

class ChatMessage(models.Model):
    chatsession = models.ForeignKey(ChatSession, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

class BoardSession(models.Model):
    chatsession = models.ForeignKey(ChatSession, on_delete=models.CASCADE)

class Button(models.Model):
    # button may be numbered 1 - 4
    button_number = models.CharField(max_length=1)

    in_board = models.ForeignKey(BoardSession, on_delete=models.CASCADE)
    is_function_bound = models.BooleanField(default=False)

    function_name = models.CharField(max_length=100, blank=True)
    led_screen_context = models.CharField(max_length=50, default="Connected")

    def pressed(self):
        # post event to Flask API
        ...
