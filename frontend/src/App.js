import React, { useState, useEffect, useRef } from "react";
import axios from "axios";
import "./App.css";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const App = () => {
  const [notes, setNotes] = useState([]);
  const [isCreating, setIsCreating] = useState(false);
  const [selectedNote, setSelectedNote] = useState(null);
  const [newNote, setNewNote] = useState({
    title: "",
    content: "",
    images: [],
    audio: null
  });
  const [isRecording, setIsRecording] = useState(false);
  const [recordingDuration, setRecordingDuration] = useState(0);
  
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const timerRef = useRef(null);
  const fileInputRef = useRef(null);

  useEffect(() => {
    fetchNotes();
  }, []);

  const fetchNotes = async () => {
    try {
      const response = await axios.get(`${API}/notes`);
      setNotes(response.data);
    } catch (error) {
      console.error("Error fetching notes:", error);
    }
  };

  const createNote = async () => {
    if (!newNote.title.trim() && !newNote.content.trim()) return;
    
    try {
      await axios.post(`${API}/notes`, newNote);
      setNewNote({ title: "", content: "", images: [], audio: null });
      setIsCreating(false);
      fetchNotes();
    } catch (error) {
      console.error("Error creating note:", error);
    }
  };

  const deleteNote = async (noteId) => {
    try {
      await axios.delete(`${API}/notes/${noteId}`);
      fetchNotes();
      setSelectedNote(null);
    } catch (error) {
      console.error("Error deleting note:", error);
    }
  };

  // Voice recording functions
  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorderRef.current = new MediaRecorder(stream);
      audioChunksRef.current = [];
      
      mediaRecorderRef.current.ondataavailable = (event) => {
        audioChunksRef.current.push(event.data);
      };
      
      mediaRecorderRef.current.onstop = () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
        const reader = new FileReader();
        reader.onloadend = () => {
          const base64Audio = reader.result.split(',')[1];
          setNewNote(prev => ({ ...prev, audio: base64Audio }));
        };
        reader.readAsDataURL(audioBlob);
        
        stream.getTracks().forEach(track => track.stop());
      };
      
      mediaRecorderRef.current.start();
      setIsRecording(true);
      setRecordingDuration(0);
      
      timerRef.current = setInterval(() => {
        setRecordingDuration(prev => prev + 1);
      }, 1000);
      
    } catch (error) {
      console.error("Error starting recording:", error);
      alert("Could not access microphone. Please check permissions.");
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      clearInterval(timerRef.current);
    }
  };

  // Image handling functions
  const handleImageUpload = (event) => {
    const files = Array.from(event.target.files);
    files.forEach(file => {
      if (file.type.startsWith('image/')) {
        const reader = new FileReader();
        reader.onloadend = () => {
          const base64Image = reader.result.split(',')[1];
          setNewNote(prev => ({
            ...prev,
            images: [...prev.images, base64Image]
          }));
        };
        reader.readAsDataURL(file);
      }
    });
  };

  const handleDragOver = (e) => {
    e.preventDefault();
  };

  const handleDrop = (e) => {
    e.preventDefault();
    const files = Array.from(e.dataTransfer.files);
    files.forEach(file => {
      if (file.type.startsWith('image/')) {
        const reader = new FileReader();
        reader.onloadend = () => {
          const base64Image = reader.result.split(',')[1];
          setNewNote(prev => ({
            ...prev,
            images: [...prev.images, base64Image]
          }));
        };
        reader.readAsDataURL(file);
      }
    });
  };

  const removeImage = (index) => {
    setNewNote(prev => ({
      ...prev,
      images: prev.images.filter((_, i) => i !== index)
    }));
  };

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-600 via-pink-500 to-orange-400">
      <div className="container mx-auto px-4 py-8">
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-white mb-2 drop-shadow-lg">
            ✨ My Notes
          </h1>
          <p className="text-white/80">Create, capture, and remember everything</p>
        </div>

        {/* Create Note Button */}
        {!isCreating && (
          <div className="text-center mb-8">
            <button
              onClick={() => setIsCreating(true)}
              className="bg-gradient-to-r from-white/20 to-white/10 backdrop-blur-sm border border-white/30 text-white px-8 py-3 rounded-full font-semibold hover:from-white/30 hover:to-white/20 transition-all duration-300 shadow-xl hover:shadow-2xl transform hover:scale-105"
            >
              + Create New Note
            </button>
          </div>
        )}

        {/* Create Note Form */}
        {isCreating && (
          <div className="bg-gradient-to-br from-white/20 to-white/10 backdrop-blur-sm border border-white/30 rounded-2xl p-6 mb-8 shadow-xl">
            <input
              type="text"
              placeholder="Note title..."
              value={newNote.title}
              onChange={(e) => setNewNote(prev => ({ ...prev, title: e.target.value }))}
              className="w-full bg-white/20 backdrop-blur-sm border border-white/30 rounded-xl px-4 py-3 text-white placeholder-white/60 mb-4 focus:outline-none focus:ring-2 focus:ring-white/50"
            />
            
            <textarea
              placeholder="Write your thoughts..."
              value={newNote.content}
              onChange={(e) => setNewNote(prev => ({ ...prev, content: e.target.value }))}
              className="w-full bg-white/20 backdrop-blur-sm border border-white/30 rounded-xl px-4 py-3 text-white placeholder-white/60 mb-4 h-32 resize-none focus:outline-none focus:ring-2 focus:ring-white/50"
              onDragOver={handleDragOver}
              onDrop={handleDrop}
            />

            {/* Image Upload Area */}
            <div className="mb-4">
              <div
                className="border-2 border-dashed border-white/40 rounded-xl p-6 text-center cursor-pointer hover:border-white/60 transition-colors"
                onDragOver={handleDragOver}
                onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}
              >
                <div className="text-white/80">
                  📸 Drop images here or click to upload
                </div>
              </div>
              <input
                ref={fileInputRef}
                type="file"
                multiple
                accept="image/*"
                onChange={handleImageUpload}
                className="hidden"
              />
            </div>

            {/* Image Previews */}
            {newNote.images.length > 0 && (
              <div className="mb-4">
                <div className="flex flex-wrap gap-3">
                  {newNote.images.map((img, index) => (
                    <div key={index} className="relative group">
                      <img
                        src={`data:image/jpeg;base64,${img}`}
                        alt={`Preview ${index}`}
                        className="w-20 h-20 object-cover rounded-lg shadow-lg"
                      />
                      <button
                        onClick={() => removeImage(index)}
                        className="absolute -top-2 -right-2 bg-red-500 text-white rounded-full w-6 h-6 text-xs hover:bg-red-600 opacity-0 group-hover:opacity-100 transition-opacity"
                      >
                        ×
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Voice Recording Controls */}
            <div className="mb-4">
              {!isRecording ? (
                <button
                  onClick={startRecording}
                  className="bg-gradient-to-r from-red-500/80 to-pink-500/80 backdrop-blur-sm border border-white/30 text-white px-4 py-2 rounded-full hover:from-red-600/80 hover:to-pink-600/80 transition-all duration-300 shadow-lg"
                >
                  🎤 Record Voice Note
                </button>
              ) : (
                <div className="flex items-center gap-4">
                  <button
                    onClick={stopRecording}
                    className="bg-gradient-to-r from-gray-600/80 to-gray-700/80 backdrop-blur-sm border border-white/30 text-white px-4 py-2 rounded-full hover:from-gray-700/80 hover:to-gray-800/80 transition-all duration-300 shadow-lg"
                  >
                    ⏹️ Stop Recording
                  </button>
                  <div className="text-white/80 flex items-center gap-2">
                    <div className="w-3 h-3 bg-red-500 rounded-full animate-pulse"></div>
                    Recording: {formatTime(recordingDuration)}
                  </div>
                </div>
              )}
              
              {newNote.audio && (
                <div className="mt-2 text-white/80">
                  ✅ Voice note recorded
                </div>
              )}
            </div>

            {/* Action Buttons */}
            <div className="flex gap-3">
              <button
                onClick={createNote}
                className="bg-gradient-to-r from-green-500/80 to-emerald-500/80 backdrop-blur-sm border border-white/30 text-white px-6 py-2 rounded-full hover:from-green-600/80 hover:to-emerald-600/80 transition-all duration-300 shadow-lg"
              >
                Save Note
              </button>
              <button
                onClick={() => {
                  setIsCreating(false);
                  setNewNote({ title: "", content: "", images: [], audio: null });
                }}
                className="bg-gradient-to-r from-gray-600/80 to-gray-700/80 backdrop-blur-sm border border-white/30 text-white px-6 py-2 rounded-full hover:from-gray-700/80 hover:to-gray-800/80 transition-all duration-300 shadow-lg"
              >
                Cancel
              </button>
            </div>
          </div>
        )}

        {/* Notes Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {notes.map((note) => (
            <div
              key={note.id}
              className="bg-gradient-to-br from-white/20 to-white/10 backdrop-blur-sm border border-white/30 rounded-2xl p-6 shadow-xl hover:shadow-2xl transition-all duration-300 cursor-pointer hover:scale-105"
              onClick={() => setSelectedNote(note)}
            >
              <h3 className="text-xl font-semibold text-white mb-2 truncate">
                {note.title || "Untitled"}
              </h3>
              <p className="text-white/80 mb-4 line-clamp-3">
                {note.content}
              </p>
              
              {/* Note attachments indicators */}
              <div className="flex items-center gap-3 mb-3">
                {note.images?.length > 0 && (
                  <div className="text-white/70 text-sm">
                    📸 {note.images.length} image{note.images.length !== 1 ? 's' : ''}
                  </div>
                )}
                {note.audio && (
                  <div className="text-white/70 text-sm">
                    🎤 Voice note
                  </div>
                )}
              </div>
              
              <div className="text-white/60 text-sm">
                {formatDate(note.created_at)}
              </div>
            </div>
          ))}
        </div>

        {/* Note Detail Modal */}
        {selectedNote && (
          <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center p-4 z-50">
            <div className="bg-gradient-to-br from-white/90 to-white/80 backdrop-blur-sm rounded-2xl p-6 max-w-2xl w-full max-h-[80vh] overflow-y-auto shadow-2xl">
              <div className="flex justify-between items-start mb-4">
                <h2 className="text-2xl font-bold text-gray-800">
                  {selectedNote.title || "Untitled"}
                </h2>
                <button
                  onClick={() => setSelectedNote(null)}
                  className="text-gray-600 hover:text-gray-800 text-xl font-bold"
                >
                  ×
                </button>
              </div>
              
              <p className="text-gray-700 mb-4 whitespace-pre-wrap">
                {selectedNote.content}
              </p>
              
              {/* Images */}
              {selectedNote.images?.length > 0 && (
                <div className="mb-4">
                  <h4 className="font-semibold text-gray-800 mb-2">Images</h4>
                  <div className="grid grid-cols-2 gap-3">
                    {selectedNote.images.map((img, index) => (
                      <img
                        key={index}
                        src={`data:image/jpeg;base64,${img}`}
                        alt={`Note image ${index}`}
                        className="w-full h-48 object-cover rounded-lg shadow-lg"
                      />
                    ))}
                  </div>
                </div>
              )}
              
              {/* Audio */}
              {selectedNote.audio && (
                <div className="mb-4">
                  <h4 className="font-semibold text-gray-800 mb-2">Voice Note</h4>
                  <audio
                    controls
                    className="w-full"
                    src={`data:audio/wav;base64,${selectedNote.audio}`}
                  />
                </div>
              )}
              
              <div className="flex justify-between items-center pt-4 border-t">
                <div className="text-gray-600 text-sm">
                  Created: {formatDate(selectedNote.created_at)}
                </div>
                <button
                  onClick={() => deleteNote(selectedNote.id)}
                  className="bg-red-500 hover:bg-red-600 text-white px-4 py-2 rounded-lg transition-colors"
                >
                  Delete Note
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default App;