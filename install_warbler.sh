#!/bin/bash

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   WARBLER SETUP - BEST OF BOTH WORLDS  ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════╝${NC}"
echo ""

# Extract the warbler.zip if it exists
if [ -f "warbler.zip" ]; then
    echo -e "${YELLOW}Extracting original Warbler files...${NC}"
    unzip -q warbler.zip
    echo -e "${GREEN}✓ Extracted${NC}"
else
    echo -e "${YELLOW}Please make sure warbler.zip is in the current directory${NC}"
    exit 1
fi

echo -e "${YELLOW}Copying original static files...${NC}"
cp -r warbler/static .
echo -e "${GREEN}✓ CSS and images copied${NC}"

echo -e "${YELLOW}Copying templates...${NC}"
cp -r warbler/templates .
echo -e "${GREEN}✓ Templates copied${NC}"

echo -e "${YELLOW}Setting up database...${NC}"
dropdb warbler 2>/dev/null || true
createdb warbler
echo -e "${GREEN}✓ Database created${NC}"

echo ""
echo -e "${GREEN}Setup complete!${NC}"
echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo "1. Update templates/users/detail.html line 32"
echo "   Change: <h4>TBD</h4>"
echo "   To: <h4><a href=\"/users/{{ user.id }}/likes\">{{ user.likes | length }}</a></h4>"
echo ""
echo "2. Run: python seed.py"
echo "3. Run: python app.py"
echo "4. Open: http://localhost:5000"
