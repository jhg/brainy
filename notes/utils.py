import os

def note_upload_path(instance, filename):
    return os.path.join(
        'users',
        str(instance.owner.id),
        'notes',
        filename
    )
