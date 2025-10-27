#!/bin/bash

# Warbler Setup and Run Script
# This script sets up and runs the Warbler application

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}"
echo "╔════════════════════════════════════════╗"
echo "║         WARBLER SETUP & RUN            ║"
echo "║      Twitter Clone Application         ║"
echo "╚════════════════════════════════════════╝"
echo -e "${NC}"

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check for Python
if ! command_exists python3 && ! command_exists python; then
    echo -e "${RED}❌ Python not found. Please install Python 3.7+${NC}"
    exit 1
fi

PYTHON_CMD=$(command_exists python3 && echo "python3" || echo "python")
echo -e "${GREEN}✓ Python found: $PYTHON_CMD${NC}"

# Check for PostgreSQL
if ! command_exists psql; then
    echo -e "${RED}❌ PostgreSQL not found. Please install PostgreSQL${NC}"
    exit 1
fi
echo -e "${GREEN}✓ PostgreSQL found${NC}"

# Check if database exists
echo ""
echo -e "${YELLOW}Checking database...${NC}"
if psql -lqt | cut -d \| -f 1 | grep -qw warbler; then
    echo -e "${GREEN}✓ Database 'warbler' exists${NC}"
    
    # Ask if user wants to reset
    read -p "Do you want to reset the database? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo -e "${YELLOW}Dropping and recreating database...${NC}"
        dropdb warbler
        createdb warbler
        echo -e "${GREEN}✓ Database reset${NC}"
    fi
else
    echo -e "${YELLOW}Creating database 'warbler'...${NC}"
    createdb warbler
    echo -e "${GREEN}✓ Database created${NC}"
fi

# Check for required Python packages
echo ""
echo -e "${YELLOW}Checking Python packages...${NC}"

REQUIRED_PACKAGES=(
    "flask"
    "flask_sqlalchemy"
    "flask_wtf"
    "flask_bcrypt"
    "psycopg2"
)

MISSING_PACKAGES=()

for package in "${REQUIRED_PACKAGES[@]}"; do
    if $PYTHON_CMD -c "import ${package//-/_}" 2>/dev/null; then
        echo -e "${GREEN}✓ ${package} installed${NC}"
    else
        echo -e "${RED}✗ ${package} not installed${NC}"
        MISSING_PACKAGES+=("$package")
    fi
done

# Install missing packages
if [ ${#MISSING_PACKAGES[@]} -gt 0 ]; then
    echo ""
    echo -e "${YELLOW}Installing missing packages...${NC}"
    pip install flask flask-sqlalchemy flask-wtf flask-bcrypt psycopg2-binary email-validator
    echo -e "${GREEN}✓ Packages installed${NC}"
fi

# Run seed script
echo ""
echo -e "${YELLOW}Setting up database tables and seed data...${NC}"
if [ -f "seed.py" ]; then
    $PYTHON_CMD seed.py
    echo -e "${GREEN}✓ Database seeded${NC}"
else
    echo -e "${RED}❌ seed.py not found. Please ensure seed.py is in the current directory.${NC}"
    exit 1
fi

# Display test users
echo ""
echo -e "${BLUE}═══════════════════════════════════════${NC}"
echo -e "${GREEN}Test Users Available:${NC}"
echo -e "${BLUE}═══════════════════════════════════════${NC}"
echo "Username: testuser  | Password: testuser"
echo "Username: abc       | Password: password"
echo "Username: efg       | Password: password"
echo "Username: hij       | Password: password"
echo "Username: testing   | Password: secret"
echo -e "${BLUE}═══════════════════════════════════════${NC}"

# Ask if user wants to run the app
echo ""
read -p "Do you want to start the application now? (y/n): " -n 1 -r
echo

if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo ""
    echo -e "${GREEN}Starting Warbler...${NC}"
    echo -e "${BLUE}═══════════════════════════════════════${NC}"
    echo -e "${GREEN}Application will be available at:${NC}"
    echo -e "${YELLOW}http://localhost:5000${NC}"
    echo -e "${BLUE}═══════════════════════════════════════${NC}"
    echo ""
    echo -e "${YELLOW}Press CTRL+C to stop the server${NC}"
    echo ""
    
    # Check if app.py exists
    if [ -f "app.py" ]; then
        $PYTHON_CMD app.py
    else
        echo -e "${RED}❌ app.py not found. Please ensure app.py is in the current directory.${NC}"
        exit 1
    fi
else
    echo ""
    echo -e "${GREEN}Setup complete!${NC}"
    echo ""
    echo -e "${YELLOW}To start the application later, run:${NC}"
    echo -e "  ${BLUE}python app.py${NC}"
    echo ""
    echo -e "${YELLOW}Or use Flask:${NC}"
    echo -e "  ${BLUE}flask run${NC}"
    echo ""
    echo -e "${GREEN}Access the app at: ${YELLOW}http://localhost:5000${NC}"
    echo ""
fi