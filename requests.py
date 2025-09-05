import requests
import os
from urllib.parse import urlparse
import uuid
import hashlib

def fetch_images(urls):
    """
    Download images from a list of URLs with safety checks,
    duplicate prevention, and error handling.
    """
    os.makedirs("Fetched_Images", exist_ok=True)

    downloaded_hashes = set()  # Store file hashes to avoid duplicates

    for url in urls:
        print(f"\n🔗 Processing: {url}")
        try:
            # Fetch the image with precautions
            response = requests.get(url, timeout=10, stream=True)
            response.raise_for_status()

            # Check important HTTP headers before saving
            content_type = response.headers.get("Content-Type", "")
            if not content_type.startswith("image/"):
                print(f"⚠ Skipping: URL does not point to an image ({content_type})")
                continue

            # Extract filename or generate one
            parsed_url = urlparse(url)
            filename = os.path.basename(parsed_url.path)
            if not filename or "." not in filename:
                ext = content_type.split("/")[-1] or "jpg"
                filename = f"image_{uuid.uuid4().hex}.{ext}"

            filepath = os.path.join("Fetched_Images", filename)

            # Save in binary mode while checking for duplicates
            file_bytes = response.content
            file_hash = hashlib.sha256(file_bytes).hexdigest()

            if file_hash in downloaded_hashes:
                print(f"⚠ Duplicate detected: {filename} (skipped)")
                continue

            with open(filepath, "wb") as file:
                file.write(file_bytes)

            downloaded_hashes.add(file_hash)
            print(f"✅ Downloaded: {filename}")
            print(f"📂 Saved at: {filepath}")

        except requests.exceptions.MissingSchema:
            print("✗ Invalid URL. Please include 'http://' or 'https://'.")
        except requests.exceptions.Timeout:
            print("✗ Request timed out. Please check your connection.")
        except requests.exceptions.HTTPError as err:
            print(f"✗ HTTP error: {err}")
        except requests.exceptions.RequestException as err:
            print(f"✗ Connection error: {err}")
        except Exception as err:
            print(f"✗ Unexpected error: {err}")


def main():
    print("=== Ubuntu Image Fetcher Pro ===")
    print("Download multiple images safely and respectfully.\n")

    # Get multiple URLs from user (comma-separated)
    user_input = input("Enter image URLs (separated by commas): ").strip()
    urls = [u.strip() for u in user_input.split(",") if u.strip()]

    if not urls:
        print("✗ No valid URLs provided. Exiting.")
        return

    fetch_images(urls)


if __name__ == "__main__":
    main()