import datetime
import tempfile
import os
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.utils.decorators import method_decorator
from django.views import View
from django.core.files.base import ContentFile
from markitdown import MarkItDown

from notes.models import Note


@method_decorator(login_required, name='dispatch')
class HomeView(View):
    template_name = 'notes/home.html'

    def get(self, request):
        return render(request, self.template_name)

    def post(self, request):
        # determine if it is using content or file : <input id="attachment" type="file" name="attachment" class="mt-1"/>
        if 'attachment' in request.FILES:
            return self.process_upload(request)
        return self.process_content(request)

    def process_content(self, request):
        content = request.POST.get('content', '')
        # check if it can be a url
        if content.startswith('http://') or content.startswith('https://'):
            url = content
            # process the url (not implemented)
        else:
            # process the text content (not implemented)
            pass
        return render(request, self.template_name)

    def process_upload(self, request):
        uploaded_file = request.FILES['attachment']
        tmp = tempfile.NamedTemporaryFile(delete=False)
        try:
            for chunk in uploaded_file.chunks():
                tmp.write(chunk)
            tmp.flush()
            tmp.close()

            md = MarkItDown()
            content = md.convert(tmp.name).text_content

            note = Note()
            note.owner = request.user
            now = datetime.datetime.now().strftime('%Y%m%d%H%M%S')
            note.file.save(f'note_{now}.md', ContentFile(content))
            note.save()

        finally:
            try:
                os.unlink(tmp.name)
            except Exception:
                pass
            uploaded_file.close()
        return redirect('home')
