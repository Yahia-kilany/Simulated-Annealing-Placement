CXX = g++

# Compiler flags
CXXFLAGS = -O3 -Wall -std=c++17

# Target executable
TARGET = placer

# Source files
SRCS = main-3.cpp \
       MasterTile.cpp \
       State.cpp \
       Parser.cpp \
       SimAnneal.cpp

# Object files
OBJS = $(SRCS:.cpp=.o)

# Default rule
all: $(TARGET)

# Link object files
$(TARGET): $(OBJS)
	$(CXX) $(CXXFLAGS) -o $(TARGET) $(OBJS)

# Compile source files
%.o: %.cpp
	$(CXX) $(CXXFLAGS) -c $< -o $@

# Clean generated files
clean:
	rm -f $(TARGET) $(OBJS)