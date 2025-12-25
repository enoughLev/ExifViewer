import os
from PIL import Image as PILImage
from PIL.ExifTags import TAGS, GPSTAGS

class ImageMetadataExtractor:
    def __init__(self, image_path):
        self.image_path = image_path
        self.image = PILImage.open(image_path)
        self.exif_data = self.get_exif_data()

    def get_exif_data(self):
        exif_data = {}
        info = self.image._getexif()
        if info:
            for tag, value in info.items():
                decoded = TAGS.get(tag, tag)
                exif_data[decoded] = value
        return exif_data

    def get_gps_info(self):
        gps_info = {}
        if "GPSInfo" in self.exif_data:
            for key in self.exif_data["GPSInfo"].keys():
                decode = GPSTAGS.get(key, key)
                gps_info[decode] = self.exif_data["GPSInfo"][key]
        return gps_info

    @staticmethod
    def convert_to_degrees(value):
        d = value[0].numerator / value[0].denominator
        m = value[1].numerator / value[1].denominator
        s = value[2].numerator / value[2].denominator
        return d + (m / 60.0) + (s / 3600.0)

    def get_coordinates(self):
        gps_info = self.get_gps_info()
        lat = None
        lon = None
        if "GPSLatitude" in gps_info and "GPSLatitudeRef" in gps_info:
            lat = self.convert_to_degrees(gps_info["GPSLatitude"])
            if gps_info["GPSLatitudeRef"] != "N":
                lat = -lat
        if "GPSLongitude" in gps_info and "GPSLongitudeRef" in gps_info:
            lon = self.convert_to_degrees(gps_info["GPSLongitude"])
            if gps_info["GPSLongitudeRef"] != "E":
                lon = -lon
        return lat, lon

    @staticmethod
    def _convert_value(value, max_depth=5, current_depth=0):
        if current_depth >= max_depth:
            return str(value)

        try:
            if hasattr(value, 'numerator') and hasattr(value, 'denominator'):
                try:
                    numerator = float(value.numerator)
                    denominator = float(value.denominator)
                    return numerator / denominator if denominator != 0 else 0.0
                except:
                    return 0.0

            elif isinstance(value, (tuple, list)):
                result = []
                for item in value:
                    if len(result) >= 100:
                        break
                    result.append(ImageMetadataExtractor._convert_value(item, max_depth, current_depth + 1))
                return result

            elif isinstance(value, dict):
                result = {}
                for key, val in value.items():
                    if len(result) >= 100:
                        break
                    str_key = str(key) if not isinstance(key, str) else key
                    result[str_key] = ImageMetadataExtractor._convert_value(val, max_depth, current_depth + 1)
                return result

            elif isinstance(value, bytes):
                try:
                    return value.decode('utf-8', errors='replace')
                except:
                    return value.hex()

            elif isinstance(value, str):
                return value

            elif isinstance(value, (int, float, bool)) or value is None:
                return value

            else:
                try:
                    return str(value)
                except:
                    return f"<{type(value).__name__}>"

        except Exception:
            return str(type(value).__name__)

    def get_metadata_dict(self):
        filename = os.path.basename(self.image_path)

        metadata = {
            "NameFile": filename,
            "Make": self.exif_data.get("Make"),
            "Model": self.exif_data.get("Model"),
            "Software": self.exif_data.get("Software"),
            "DateTime": self.exif_data.get("DateTime"),
            "HostComputer": self.exif_data.get("HostComputer"),
            "Mode": self.image.mode,
            "Flash": self.exif_data.get("Flash"),
            "ColorSpace": self.exif_data.get("ColorSpace"),
            "ExifImageWidth": self.exif_data.get("ExifImageWidth"),
            "ExifImageHeight": self.exif_data.get("ExifImageHeight"),
            "OffsetTime": self.exif_data.get("OffsetTime"),
        }

        gps_info = self.get_gps_info()
        if gps_info:
            latitude, longitude = self.get_coordinates()
            metadata["Latitude"] = latitude
            metadata["Longitude"] = longitude
        else:
            metadata["Latitude"] = None
            metadata["Longitude"] = None

        return metadata

    def get_serializable_exif_data(self):
        serializable_data = {}

        safe_tags = {
            'Make', 'Model', 'Software', 'DateTime', 'DateTimeOriginal', 'DateTimeDigitized',
            'HostComputer', 'Orientation', 'ImageWidth', 'ImageLength', 'ResolutionUnit',
            'XResolution', 'YResolution', 'Flash', 'ColorSpace', 'ExifImageWidth', 'ExifImageHeight',
            'FocalLength', 'FNumber', 'ExposureTime', 'ISOSpeedRatings', 'ShutterSpeedValue',
            'ApertureValue', 'BrightnessValue', 'ExposureBiasValue', 'MaxApertureValue',
            'LightSource', 'MeteringMode', 'FlashPixVersion', 'ColorSpace', 'ExifImageWidth',
            'ExifImageHeight', 'FocalPlaneXResolution', 'FocalPlaneYResolution', 'FocalPlaneResolutionUnit',
            'SensingMethod', 'FileSource', 'SceneType', 'CustomRendered', 'ExposureMode',
            'WhiteBalance', 'DigitalZoomRatio', 'FocalLengthIn35mmFilm', 'SceneCaptureType',
            'GainControl', 'Contrast', 'Saturation', 'Sharpness', 'SubjectDistanceRange'
        }

        for key, value in self.exif_data.items():
            try:
                converted_value = self._convert_value(value)
                import json
                json.dumps(converted_value)
                serializable_data[key] = converted_value
            except (TypeError, ValueError):
                continue

        return serializable_data

def extract_metadata(filepath):
    try:
        extractor = ImageMetadataExtractor(filepath)
        metadata_dict = extractor.get_metadata_dict()

        metadata = {
            'width': extractor.image.width,
            'height': extractor.image.height,
            'format': extractor.image.format.lower() if extractor.image.format else None,
            'mime_type': f'image/{extractor.image.format.lower()}' if extractor.image.format else None,
            'camera_make': metadata_dict.get("Make"),
            'camera_model': metadata_dict.get("Model"),
            'lens_model': extractor.exif_data.get("LensModel"),
            'focal_length': None,
            'aperture': None,
            'shutter_speed': None,
            'iso': None,
            'date_taken': metadata_dict.get("DateTime"),
            'latitude': metadata_dict.get("Latitude"),
            'longitude': metadata_dict.get("Longitude")
        }

        focal_length = extractor.exif_data.get("FocalLength")
        if focal_length:
            try:
                metadata['focal_length'] = extractor._convert_value(focal_length)
            except:
                pass

        aperture = extractor.exif_data.get("FNumber")
        if aperture:
            try:
                metadata['aperture'] = extractor._convert_value(aperture)
            except:
                pass

        exposure_time = extractor.exif_data.get("ExposureTime")
        if exposure_time:
            try:
                converted_value = extractor._convert_value(exposure_time)
                if isinstance(converted_value, float):
                    if converted_value < 1:
                        denominator = int(1 / converted_value)
                        metadata['shutter_speed'] = f"1/{denominator}"
                    else:
                        metadata['shutter_speed'] = str(converted_value)
                else:
                    metadata['shutter_speed'] = str(converted_value)
            except:
                metadata['shutter_speed'] = str(exposure_time)

        iso = extractor.exif_data.get("ISOSpeedRatings")
        if iso:
            try:
                converted_iso = extractor._convert_value(iso)
                if isinstance(converted_iso, (int, float)):
                    metadata['iso'] = int(converted_iso)
                else:
                    metadata['iso'] = int(iso) if isinstance(iso, (int, str)) else None
            except:
                pass

        if metadata['date_taken'] and isinstance(metadata['date_taken'], str):
            try:
                from datetime import datetime
                metadata['date_taken'] = datetime.strptime(metadata['date_taken'], '%Y:%m:%d %H:%M:%S')
            except:
                pass

        return metadata, extractor.get_serializable_exif_data(), extractor.get_metadata_dict()

    except Exception:
        return {}, {}, {}

def create_thumbnail(filepath, filename, size=(300, 300)):
    try:
        with PILImage.open(filepath) as img:
            img.thumbnail(size, PILImage.Resampling.LANCZOS)

            upload_dir = os.path.dirname(filepath)
            thumbnail_dir = os.path.join(upload_dir, 'thumbnails')
            os.makedirs(thumbnail_dir, exist_ok=True)

            name, ext = os.path.splitext(filename)
            thumbnail_filename = f"{name}_thumb{ext}"
            thumbnail_path = os.path.join(thumbnail_dir, thumbnail_filename)
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")

            img.save(thumbnail_path, 'JPEG', quality=85)
            return thumbnail_path

    except Exception:
        return None

def validate_image_file(filepath):
    try:
        with PILImage.open(filepath) as img:
            img.verify()
        return True
    except Exception:
        return False
