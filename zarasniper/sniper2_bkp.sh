#!/bin/bash

# Check if the correct number of arguments is provided
if [ "$#" -ne 2 ]; then
    echo "Usage: $0 <URL> <SIZE>"
    exit 1
fi

# Parameters
URL="$1"
SIZE="$2"

# Custom HTTP headers
USER_AGENT="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/88.0.4324.182 Safari/537.36"

# Fetch the page content using curl with the custom user-agent header
HTML_CONTENT=$(curl -s -A "$USER_AGENT" "$URL")

# Extract the available sizes
AVAILABLE_SIZES=$(echo "$HTML_CONTENT" | xmllint --html --xpath '//body' - 2>/dev/null | xmllint --html --xpath '//div[contains(@class, "size-selector")]' - 2>/dev/null | xmllint --html --xpath '//li/button[@data-qa-action="size-in-stock"]/div[@class="product-size-info"]/div[@class="product-size-info__container"]/div[@class="product-size-info__size"]/div[@class="product-size-info__main-label"]/text()' - 2>/dev/null)

# Check if the desired size is in the list of available sizes
if echo "$AVAILABLE_SIZES" | grep -q "$SIZE"; then
    echo -n "Size $SIZE is available.   "
    echo `date`
    say success
else
    echo "Size $SIZE not found or not available."
fi

