/**
 * ALSO AVAILABLE ON OPENPROCESSING.ORG:
 * https://www.openprocessing.org/sketch/581378
 * 
 * FEATURED ON REDDIT /R/CODES:
 * https://www.reddit.com/r/codes/comments/98ob9q/glyph_line_encoding/
 * */
var colors = [ //colors to use for lines
    color(255, 60, 0),
    color(0, 119, 255),
    color(255, 255, 0),
    color(0, 222, 26)
];
var backgroundColor = color(0); //color of the background
var displayString = "Water is the transparent, tasteless, odorless, and nearly colorless chemical substance that is the main constituent of Earth's streams, lakes, and oceans, and the fluids of most living organisms, and that is vital for all known forms of life."; //string to output

//converts letter to char code
var toCharCode = function(char) {
    return char.toString().charCodeAt(0) & 0xFF;
};

//draws a line with the given line type, types from 0 to 2
var typedLine = function(x1, y1, x2, y2, thickness, type, colorFactor, endPoint) {
    //joints
    strokeWeight(thickness * 2);
    point(x1, y1);
    if (endPoint) {
        point(x2, y2);
    }
    
    //for dashed and two part
    var start = new PVector(x1, y1);
    var end = new PVector(x2, y2);
    var diff = PVector.sub(end, start);
    
    //line types
    switch (type) {
    default:
    case 0:
        //normal line
        strokeWeight(thickness);
        line(x1, y1, x2, y2);
        break;
    case 1:
    case 4:
        //thicker two part line for overlapping solid lines
        var halfLine = type === 4;
        
        //two part line
        strokeWeight(thickness * (halfLine ? 0.8 : 0.5));
        diff.rotate(-HALF_PI);
        diff.normalize();
        diff.mult(thickness * (halfLine ? 0.3 : 0.666));
        var startNew = PVector.add(start, diff);
        var endNew = PVector.add(end, diff);
        line(startNew.x, startNew.y, endNew.x, endNew.y);
        diff.mult(2);
        startNew.sub(diff);
        endNew.sub(diff);
        line(startNew.x, startNew.y, endNew.x, endNew.y);
        break;
    case 2:
        //dashed line
        strokeWeight(thickness);
        var dashDist = thickness * 2.6;
        var amount = ceil(diff.mag() / dashDist);
        var lengthRatio = 0.65;
        var dashDiff = PVector.mult(diff, (1 / amount) * lengthRatio);
        for (var i = 0; i < amount; i ++) {
            var current = PVector.add(start, PVector.mult(diff, i / amount));
            var next = PVector.add(current, dashDiff);
            line(current.x, current.y, next.x, next.y);
        }
        break;
    case 3:
        //dotted line
        strokeWeight(thickness * 0.9);
        var dotDist = thickness * 1.45;
        var amount = ceil(diff.mag() / dotDist);
        for (var i = colorFactor > 0.5 ? 0.5 : 0; i < amount; i ++) {
            var current = PVector.add(start, PVector.mult(diff, i / amount));
            point(current.x, current.y);
        }
        break;
    }
};

//draws a number as a glyph
var drawGlyph = function(prevValues, chars, colors, xSize, ySize, thickness, endPoint) {
    //draw char lines
    var drawValues = chars.map(function(char, charIndex) {
        //get prev values for this char
        var prev = prevValues[charIndex];
        
        //we use 4 inputs and outputs and 4 different line types (4^3 = 64)
        
        //calculate the offset value for all three categories
        var offsets = [floor(char / 4) % 4, char % 4, floor(char / 16)];
        
        //apply offsets to old values
        var values = offsets.map(function(offset, index, offsets) {
            //add to corresponding prevValue and wrap
            return (prev[index] + offset + 1) % 4; // + offsets[(index + 1) % offsets.length]
        });
        
        //copy values to prev values
        prevValues[charIndex] = values;
        
        //return drawing values array
        values[3] = prev[1];
        values[4] = colors[charIndex];
        return values;
    });
    
    //sort ordering with most transparent being at the top and most solid at the bottom
    drawValues.sort(function(a, b) {
        return a[2] - b[2];
    });
    
    //draw lines
    drawValues.forEach(function(values, index) {
        var colorFactor = index / colors.length;
        
        //set color for this char line
        stroke(values[4]);
        fill(values[4]);
        
        //draw lines from prev to current and from current to second current
        typedLine(0, values[3] * ySize, xSize, values[0] * ySize, thickness, values[2], colorFactor, endPoint);
        typedLine(xSize, values[0] * ySize, xSize * 2, values[1] * ySize, thickness, values[2], colorFactor, endPoint);
    });
    
    //return prevValues that are now the new ones
    return prevValues;
};

//draws a number of glpyhs
var drawGlyphs = function(str, colors, x, y, maxX, maxY, lineSpacing, xSize, ySize, thickness) {
    //preprocess string
    str = str.toUpperCase().split("").map(toCharCode).map(function(num) {
        return constrain(num, 32, 96) - 32;
    });
    
    //splitting length is length of colors
    var splitLength = colors.length;
    
    //last value config
    var lastVals = Array(splitLength).fill(0).map(function(n, i) { return [i, i, i]; });
    
    //move to position
    pushMatrix();
    translate(x, y);
    
    //set stroke weight
    strokeCap(SQUARE);
    
    //current drawing position
    var currentPos = new PVector(0, 0);
    var rotation = 0;
    
    //draw glphs and split into pairs of splitLength
    for (var i = 0; i < str.length; i += splitLength) {
        //move to position
        pushMatrix();
        translate(currentPos.x, currentPos.y);
        
        //increment position to the right
        currentPos.add(xSize * 2, 0);
        
        //set to true if end points need to be drawn
        var drawEndPoints = false;
        
        //flow to next line if maxX reached
        if (currentPos.x + xSize * 2 > maxX) {
            currentPos.y += ySize + lineSpacing;
            currentPos.x = 0;
            
            //set flag because we're starting a new line
            drawEndPoints = true;
        }
        
        //check if we're at end of values
        if (i + splitLength >= str.length) {
            drawEndPoints = true;
        }
        
        //gte part of values to display
        var displayValues = str.slice(i, i + splitLength);
        
        //lengthen if too short
        if (displayValues.length < splitLength) {
            Array.prototype.push.apply(displayValues, new Array(splitLength - displayValues.length).fill(0));
        }
        
        //draw glyph with last vals
        lastVals = drawGlyph(lastVals, displayValues, colors, xSize, ySize / 4, thickness, drawEndPoints);
        popMatrix();
        
        
    }
    popMatrix();
};

//setup for differently configured environments
smooth();
angleMode = "radians";

//draw background with given color
background(backgroundColor);

drawGlyphs(displayString, colors, 20, 40, width - 10, height - 10, 10, 20, 100, 5);

var draw = function() { };
