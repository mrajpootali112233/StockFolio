#!/bin/bash

# Create uploads directory if it doesn't exist
mkdir -p uploads

# Set proper permissions
chmod 755 uploads

# Install dependencies
pip install -r requirements.txt

# Run database migrations if needed
# Note: For Vercel, you might want to handle migrations differently
# as the filesystem is read-only after deployment
echo "Build completed successfully!"
