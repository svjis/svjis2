import os
import re
from django.template.defaultfilters import slugify
from django.utils import timezone


def unique_slugify(instance, value, slug_field_name='slug', queryset=None, slug_separator='-'):
    """
    From: https://djangosnippets.org/snippets/690/
    Calculates and stores a unique slug of ``value`` for an instance.

    ``slug_field_name`` should be a string matching the name of the field to
    store the slug in (and the field to check against for uniqueness).

    ``queryset`` usually doesn't need to be explicitly provided - it'll default
    to using the ``.all()`` queryset from the model's default manager.
    """
    slug_field = instance._meta.get_field(slug_field_name)

    slug = getattr(instance, slug_field.attname)
    slug_len = slug_field.max_length

    # Sort out the initial slug, limiting its length if necessary.
    slug = slugify(value)
    if slug_len:
        slug = slug[:slug_len]
    slug = _slug_strip(slug, slug_separator)
    original_slug = slug

    # Create the queryset if one wasn't explicitly provided and exclude the
    # current instance from the queryset.
    if queryset is None:
        queryset = instance.__class__._default_manager.all()
    if instance.pk:
        queryset = queryset.exclude(pk=instance.pk)

    # Find a unique slug. If one matches, at '-2' to the end and try again
    # (then '-3', etc).
    next = 2
    while not slug or queryset.filter(**{slug_field_name: slug}):
        slug = original_slug
        end = f'{slug_separator}{next}'
        if slug_len and len(slug) + len(end) > slug_len:
            slug = slug[: slug_len - len(end)]
            slug = _slug_strip(slug, slug_separator)
        slug = f'{slug}{end}'
        next += 1

    setattr(instance, slug_field.attname, slug)


def _slug_strip(value, separator='-'):
    """
    Cleans up a slug by removing slug separator characters that occur at the
    beginning or end of a slug.

    If an alternate separator is used, it will also replace any instances of
    the default '-' separator with the new separator.
    """
    separator = separator or ''
    if separator == '-' or not separator:
        re_sep = '-'
    else:
        re_sep = '(?:-|%s)' % re.escape(separator)
    # Remove multiple instances and if an alternate separator is provided,
    # replace the default '-' separator.
    if separator != re_sep:
        value = re.sub('%s+' % re_sep, separator, value)
    # Remove separator from the beginning and end of the slug.
    if separator:
        if separator != '-':
            re_sep = re.escape(separator)
        value = re.sub(rf'^{re_sep}+|{re_sep}+$', '', value)
    return value


def get_asset_extension(basename):
    _file_name, file_extension = os.path.splitext(basename)
    return file_extension[1:].lower()


def get_asset_type(basename):
    DOCUMENT_EXT = ['doc', 'docx', 'htm', 'html', 'pdf', 'pps', 'ppsx', 'txt', 'xls', 'xlsx', 'zip']
    PICTURE_EXT = ['gif', 'jpeg', 'jpg', 'png', 'webp']
    VIDEO_EXT = ['mpg', 'mpeg', 'mov', 'mp4', 'avi', 'wmv', 'webm']

    file_extension = get_asset_extension(basename)
    if file_extension in DOCUMENT_EXT:
        return 'DOCUMENT'
    elif file_extension in PICTURE_EXT:
        return 'PICTURE'
    elif file_extension in VIDEO_EXT:
        return 'VIDEO'
    else:
        return 'UNKNOWN'


def get_asset_icon(basename):
    asset_type = get_asset_type(basename)

    if asset_type == 'DOCUMENT':
        file_extension = get_asset_extension(basename)
        return f'Files_{file_extension.lower()}.gif'
    elif asset_type == 'PICTURE':
        return 'attach_image.gif'
    elif asset_type == 'VIDEO':
        return 'attach_video.gif'
    else:
        return 'Files_unknown.gif'


def get_age_in_minutes(timestamp_from_model) -> int | None:
    current_time = timezone.now()
    if timestamp_from_model:
        time_difference = current_time - timestamp_from_model
        return int(time_difference.total_seconds() / 60)
    else:
        return None
