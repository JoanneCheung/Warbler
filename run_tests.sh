#!/bin/bash

# Warbler Test Runner Script
# Makes running tests easier

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}=== Warbler Test Suite ===${NC}\n"

# Check if warbler-test database exists
if ! psql -lqt | cut -d \| -f 1 | grep -qw warbler-test; then
    echo -e "${YELLOW}Creating warbler-test database...${NC}"
    createdb warbler-test
    echo -e "${GREEN}✓ Test database created${NC}\n"
else
    echo -e "${GREEN}✓ Test database exists${NC}\n"
fi

# Function to run tests
run_test() {
    local test_file=$1
    local test_name=$2
    
    echo -e "${YELLOW}Running $test_name...${NC}"
    
    if FLASK_ENV=production python -m unittest $test_file 2>&1 | tee /tmp/test_output.txt; then
        echo -e "${GREEN}✓ $test_name passed${NC}\n"
        return 0
    else
        echo -e "${RED}✗ $test_name failed${NC}\n"
        return 1
    fi
}

# Parse command line arguments
if [ "$1" == "all" ] || [ -z "$1" ]; then
    echo -e "${YELLOW}Running all tests...${NC}\n"
    
    passed=0
    failed=0
    
    # Run each test file
    if run_test "test_user_model.py" "User Model Tests"; then
        ((passed++))
    else
        ((failed++))
    fi
    
    if run_test "test_message_model.py" "Message Model Tests"; then
        ((passed++))
    else
        ((failed++))
    fi
    
    if run_test "test_user_views.py" "User Views Tests"; then
        ((passed++))
    else
        ((failed++))
    fi
    
    if run_test "test_message_views.py" "Message Views Tests"; then
        ((passed++))
    else
        ((failed++))
    fi
    
    # Summary
    echo -e "${YELLOW}=== Test Summary ===${NC}"
    echo -e "${GREEN}Passed: $passed${NC}"
    if [ $failed -gt 0 ]; then
        echo -e "${RED}Failed: $failed${NC}"
        exit 1
    else
        echo -e "${GREEN}All tests passed! 🎉${NC}"
        exit 0
    fi

elif [ "$1" == "user-model" ]; then
    run_test "test_user_model.py" "User Model Tests"
    
elif [ "$1" == "message-model" ]; then
    run_test "test_message_model.py" "Message Model Tests"
    
elif [ "$1" == "user-views" ]; then
    run_test "test_user_views.py" "User Views Tests"
    
elif [ "$1" == "message-views" ]; then
    run_test "test_message_views.py" "Message Views Tests"
    
elif [ "$1" == "models" ]; then
    echo -e "${YELLOW}Running all model tests...${NC}\n"
    run_test "test_user_model.py" "User Model Tests"
    run_test "test_message_model.py" "Message Model Tests"
    
elif [ "$1" == "views" ]; then
    echo -e "${YELLOW}Running all view tests...${NC}\n"
    run_test "test_user_views.py" "User Views Tests"
    run_test "test_message_views.py" "Message Views Tests"
    
elif [ "$1" == "help" ] || [ "$1" == "-h" ] || [ "$1" == "--help" ]; then
    echo "Usage: ./run_tests.sh [option]"
    echo ""
    echo "Options:"
    echo "  all            Run all tests (default)"
    echo "  user-model     Run user model tests only"
    echo "  message-model  Run message model tests only"
    echo "  user-views     Run user views tests only"
    echo "  message-views  Run message views tests only"
    echo "  models         Run all model tests"
    echo "  views          Run all view tests"
    echo "  help           Show this help message"
    echo ""
    echo "Examples:"
    echo "  ./run_tests.sh"
    echo "  ./run_tests.sh all"
    echo "  ./run_tests.sh user-model"
    echo "  ./run_tests.sh models"
    
else
    echo -e "${RED}Unknown option: $1${NC}"
    echo "Run './run_tests.sh help' for usage information"
    exit 1
fi